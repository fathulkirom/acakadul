import { spawn } from 'node:child_process';
import { spawnSync } from 'node:child_process';
import { readFile, mkdir, writeFile } from 'node:fs/promises';
import { createHash } from 'node:crypto';
import { resolve, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import os from 'node:os';

const root=resolve(dirname(fileURLToPath(import.meta.url)),'../../..');
const timeline=JSON.parse(await readFile(resolve(root,'production/EP001/TIMELINE.json'),'utf8'));
const capture=resolve(root,'production/EP001/visual/capture-review.mjs');
const outputDir=resolve(root,'production/EP001/benchmarks');
await mkdir(outputDir,{recursive:true});
const cliArgs=process.argv.slice(2);
const parallelArg=cliArgs.indexOf('--parallel');
const parallel=parallelArg<0?1:Number(cliArgs[parallelArg+1]);
if(!Number.isInteger(parallel)||parallel<1||parallel>8)throw new Error('--parallel must be an integer from 1 through 8');
const resourceSamples=[];
let activeCapturePid=null;
function sampleResources(){
  const pressure=spawnSync('memory_pressure',['-Q'],{encoding:'utf8',timeout:3000});
  const freePercent=Number(/free percentage:\s*(\d+)%/i.exec(pressure.stdout??'')?.[1]);
  const swap=spawnSync('sysctl',['vm.swapusage'],{encoding:'utf8',timeout:3000});
  const swapUsedMiB=Number(/used\s*=\s*([\d.]+)M/i.exec(swap.stdout??'')?.[1]);
  const ps=spawnSync('ps',['-A','-o','pid=,ppid=,rss='],{encoding:'utf8',timeout:3000});
  const processes=(ps.stdout??'').trim().split('\n').map(line=>line.trim().split(/\s+/).map(Number)).filter(row=>row.length===3&&row.every(Number.isFinite));
  const children=new Map(); for(const [pid,ppid,rss] of processes){const group=children.get(ppid)??[];group.push({pid,rss});children.set(ppid,group);}
  let jobTreeRssMiB=null;
  if(activeCapturePid!==null){let total=processes.find(([pid])=>pid===activeCapturePid)?.[2]??0;const todo=[activeCapturePid],seen=new Set();while(todo.length){const parent=todo.pop();if(seen.has(parent))continue;seen.add(parent);for(const child of children.get(parent)??[]){total+=child.rss;todo.push(child.pid);}}jobTreeRssMiB=Number((total/1024).toFixed(1));}
  resourceSamples.push({sampled_at:new Date().toISOString(),memory_pressure_free_percent:Number.isFinite(freePercent)?freePercent:null,swap_used_mib:Number.isFinite(swapUsedMiB)?swapUsedMiB:null,capture_process_tree_rss_mib:jobTreeRssMiB});
}
sampleResources();
const sampler=setInterval(sampleResources,1000);
const runs=[];
try{for(const benchmark of timeline.render.benchmarks) {
  const out=resolve('/tmp/acakadul-benchmark',`${benchmark.id}.mp4`);
  const child=spawn(process.execPath,[capture,'--start',String(benchmark.start_frame),'--end',String(benchmark.end_frame),'--repeat','4','--parallel',String(parallel),'--transfer','png','--out',out],{cwd:root,stdio:['ignore','pipe','pipe'],shell:false});
  activeCapturePid=child.pid;
  let stdout='',stderr=''; child.stdout.setEncoding('utf8'); child.stderr.setEncoding('utf8');
  child.stdout.on('data',x=>stdout+=x); child.stderr.on('data',x=>stderr+=x);
  const code=await new Promise((resolveCode,reject)=>{child.once('error',reject);child.once('close',resolveCode)});
  activeCapturePid=null;
  if(code!==0) throw new Error(`${benchmark.id} failed (${code}): ${stderr.slice(-4000)}`);
  const result=JSON.parse(stdout);
  result.encoded_output_validation=result.passes.map(pass=>{
    const probe=spawnSync(process.env.FFPROBE_PATH||'ffprobe',['-v','error','-count_frames','-select_streams','v:0','-show_entries','stream=codec_name,width,height,avg_frame_rate,nb_read_frames','-of','json',pass.output],{encoding:'utf8',shell:false});
    if(probe.status!==0)throw new Error(`${benchmark.id} output probe failed: ${probe.stderr}`);
    const stream=JSON.parse(probe.stdout).streams?.[0];
    const valid=stream?.codec_name==='h264'&&stream.width===1920&&stream.height===1080&&stream.avg_frame_rate==='24/1'&&Number(stream.nb_read_frames)===benchmark.end_frame-benchmark.start_frame;
    if(!valid)throw new Error(`${benchmark.id} output failed H.264/1920x1080/24fps/frame-count check: ${JSON.stringify(stream)}`);
    return {output:pass.output,codec:stream.codec_name,width:stream.width,height:stream.height,frame_rate:stream.avg_frame_rate,decoded_frames:Number(stream.nb_read_frames),valid};
  });
  runs.push(result);
  console.log(`${benchmark.id}: ${runs.at(-1).passes.map(p=>`${p.fps.toFixed(2)}fps/${p.seconds.toFixed(2)}s`).join(', ')}`);
}}finally{clearInterval(sampler);sampleResources();}
const hash=async path=>createHash('sha256').update(await readFile(path)).digest('hex');
const visualSource={render:{fps:timeline.render.fps,width:timeline.render.width,height:timeline.render.height,engine:timeline.render.engine,style:timeline.render.style,geometry:timeline.render.geometry},sequences:timeline.sequences,subshots:timeline.subshots,cues:timeline.cues,audio:{audio_hz:timeline.audio_hz,speech:timeline.audio?.speech}};
const ffmpegVersion=spawnSync(process.env.FFMPEG_PATH||'ffmpeg',['-version'],{encoding:'utf8',shell:false}).stdout?.split('\n')[0]??null;
const report={
  captured_at:new Date().toISOString(),host:os.hostname(),platform:`${os.platform()} ${os.arch()}`,cpu:os.cpus()[0]?.model,logical_cpus:os.cpus().length,total_system_ram_mib:Math.round(os.totalmem()/1048576),
  protocol:{cold_runs:1,warm_runs:3,run_order:'same headed Chrome process per window; first pass cold, next three warm',parallel_webgl_contexts:parallel,capture:'full 1920x1080 WebGL draw, lossless PNG canvas readback, bounded FFmpeg pipe, VideoToolbox encode and final drain',software_fallback:false},
  transfer:'lossless PNG (parity checked against sRGB WebGL target: PSNR infinity, SSIM 1.0)',
  renderer:runs[0]?.gpu,encoder:'h264_videotoolbox',ffmpeg_version:ffmpegVersion,target_fps:timeline.render.target_render_fps,
  source_sha256:{visual_timeline:createHash('sha256').update(JSON.stringify(visualSource)).digest('hex'),frame_renderer:await hash(resolve(root,'production/EP001/visual/render-frame.mjs')),capture:await hash(capture),benchmark_runner:await hash(fileURLToPath(import.meta.url)),package_lock:await hash(resolve(root,'package-lock.json'))},results:runs,
  resource_sampling:{interval_ms:1000,samples:resourceSamples,minimum_memory_pressure_free_percent:Math.min(...resourceSamples.map(x=>x.memory_pressure_free_percent).filter(Number.isFinite)),maximum_swap_used_mib:Math.max(...resourceSamples.map(x=>x.swap_used_mib).filter(Number.isFinite)),peak_capture_process_tree_rss_mib:Math.max(...resourceSamples.map(x=>x.capture_process_tree_rss_mib).filter(Number.isFinite)),peak_node_rss_mib:Math.max(...runs.flatMap(x=>x.passes.map(p=>p.peak_node_rss_mib)))},
  gpu_resource_telemetry:'unavailable through exposed Chromium/WebGL API; gate remains not established',
};
const path=resolve(outputDir,'macos-m4-benchmark.json');
await writeFile(path,`${JSON.stringify(report,null,2)}\n`,'utf8');
console.log(JSON.stringify({report:path,all_windows:runs.length,mean_warm_fps:runs.map(r=>r.passes.slice(1).reduce((s,p)=>s+p.fps,0)/3)},null,2));
