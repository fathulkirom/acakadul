import { createServer } from 'node:http';
import { spawn } from 'node:child_process';
import { once } from 'node:events';
import { resolve, dirname } from 'node:path';
import { existsSync, mkdirSync, rmSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { renderFrameSvg } from './render-frame.mjs';
import { chromium } from 'playwright';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '../../..');
const args = process.argv.slice(2);
const option = (name, fallback) => {
  const i = args.indexOf(name);
  return i < 0 ? fallback : args[i + 1];
};
const start = Number(option('--start', '240'));
const end = Number(option('--end', String(start + 48)));
const repeat = Number(option('--repeat', '1'));
const parallel = Number(option('--parallel', '1'));
const transfer = option('--transfer', 'png');
const output = resolve(option('--out', `/tmp/acakadul-review-${start}-${end}.mp4`));
mkdirSync(dirname(output),{recursive:true});
const ffmpegPath = process.env.PATH.split(':').map((p)=>resolve(p,'ffmpeg')).find(existsSync);
if (!ffmpegPath) throw new Error('FFmpeg is not present on PATH');
if (!Number.isInteger(start) || !Number.isInteger(end) || end <= start || !Number.isInteger(repeat) || repeat < 1 || !Number.isInteger(parallel) || parallel < 1 || parallel > 8 || !['raw','png'].includes(transfer)) throw new Error('Expected a valid half-open frame range, repeat count, parallel count (1–8) and transfer mode');
const maxFrameBytes=transfer==='raw'?1920*1080*4:16*1024*1024;

const html = `<!doctype html><meta charset="utf-8"><canvas id="c" width="1920" height="1080"></canvas><script type="module">
import * as THREE from '/node_modules/three/build/three.module.js';
const canvas = document.querySelector('#c');
const renderer = new THREE.WebGLRenderer({ canvas, alpha: false, antialias: false, preserveDrawingBuffer: true, powerPreference: 'high-performance' });
renderer.setSize(1920,1080,false);
renderer.setPixelRatio(1);
renderer.outputColorSpace = THREE.SRGBColorSpace;
const scene = new THREE.Scene();
const camera = new THREE.OrthographicCamera(-1,1,1,-1,0.1,10); camera.position.z=1;
const geometry = new THREE.PlaneGeometry(2,2);
const material = new THREE.MeshBasicMaterial({ color: 0xffffff, toneMapped: false });
const texture = new THREE.Texture(); texture.colorSpace=THREE.SRGBColorSpace; material.map=texture;
scene.add(new THREE.Mesh(geometry,material));
const target = ${transfer==='raw' ? 'new THREE.WebGLRenderTarget(1920,1080,{ format:THREE.RGBAFormat, type:THREE.UnsignedByteType, depthBuffer:false, stencilBuffer:false })' : 'null'};
if(target) target.texture.colorSpace=THREE.SRGBColorSpace;
const gl=renderer.getContext(), ext=gl.getExtension('WEBGL_debug_renderer_info');
window.captureInfo={ vendor: ext ? gl.getParameter(ext.UNMASKED_VENDOR_WEBGL) : gl.getParameter(gl.VENDOR), renderer: ext ? gl.getParameter(ext.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER), version:gl.getParameter(gl.VERSION), three:THREE.REVISION };
window.renderSvg=async (svg)=>{
 let t=performance.now(); const blob=new Blob([svg],{type:'image/svg+xml'}); const url=URL.createObjectURL(blob); const image=new Image();
 await new Promise((ok,bad)=>{image.onload=ok;image.onerror=bad;image.src=url}); URL.revokeObjectURL(url);
 const imageDecodeMs=performance.now()-t; t=performance.now();
 texture.image=image; texture.needsUpdate=true; renderer.setRenderTarget(target); renderer.render(scene,camera);
 const drawSubmitMs=performance.now()-t; t=performance.now();
 ${transfer==='png' ? "const png=await new Promise((ok,bad)=>canvas.toBlob(blob=>blob?ok(blob):bad(new Error('PNG capture failed')),'image/png')); const captureMs=performance.now()-t; return {pixels:png,imageDecodeMs,drawSubmitMs,readbackMs:captureMs};" : `if(typeof renderer.readRenderTargetPixelsAsync!=='function') throw new Error('Three.js async WebGL2 readback is unavailable; refusing synchronous fallback');
 const pixels=new Uint8Array(1920*1080*4); await renderer.readRenderTargetPixelsAsync(target,0,0,1920,1080,pixels);
 const readbackMs=performance.now()-t;
 const row=1920*4, flipped=new Uint8Array(pixels.length); for(let y=0;y<1080;y++) flipped.set(pixels.subarray(y*row,(y+1)*row),(1079-y)*row);
 URL.revokeObjectURL(url); return {pixels:flipped,imageDecodeMs,drawSubmitMs,readbackMs};`}
};
</script>`;
let ffmpeg;
let currentOutputPath=null;
let nextRawFrame=start;
const pendingRawFrames=new Map();
let rawDrainActive=false;
async function drainRawFrames(){
  if(rawDrainActive)return;
  rawDrainActive=true;
  try{
    while(pendingRawFrames.has(nextRawFrame)){
      const {pixels,response}=pendingRawFrames.get(nextRawFrame); pendingRawFrames.delete(nextRawFrame);
      const writeStarted=performance.now();
      if(!ffmpeg.stdin.write(pixels))await once(ffmpeg.stdin,'drain');
      response.setHeader('x-ffmpeg-write-ms',(performance.now()-writeStarted).toFixed(3));
      response.writeHead(204).end(); nextRawFrame++;
    }
  }finally{
    rawDrainActive=false;
    if(pendingRawFrames.has(nextRawFrame))void drainRawFrames();
  }
}
const server = createServer(async (req, res) => {
  const url = new URL(req.url, 'http://127.0.0.1');
  if (url.pathname === '/frame' && req.method === 'POST') {
    try {
      const chunks=[]; let length=0;
      for await (const chunk of req) { length+=chunk.length; if(length>maxFrameBytes) throw new Error('Oversized frame'); chunks.push(chunk); }
      if((transfer==='raw' && length!==1920*1080*4) || length===0 || !ffmpeg || ffmpeg.stdin.destroyed) throw new Error(`Invalid frame transfer: ${length} bytes`);
      if(transfer==='raw'){
        const frameNumber=Number(url.searchParams.get('frame'));
        if(!Number.isInteger(frameNumber)||frameNumber<start||frameNumber>=end||pendingRawFrames.has(frameNumber)||frameNumber<nextRawFrame)throw new Error(`Invalid or duplicate raw frame number: ${frameNumber}`);
        pendingRawFrames.set(frameNumber,{pixels:Buffer.concat(chunks,length),response:res});
        void drainRawFrames();
      }else{
        const writeStarted=performance.now();
        if(!ffmpeg.stdin.write(Buffer.concat(chunks,length))) await once(ffmpeg.stdin,'drain');
        res.setHeader('x-ffmpeg-write-ms',(performance.now()-writeStarted).toFixed(3));
        res.writeHead(204).end();
      }
    } catch(error) { res.writeHead(500).end(error.message); }
    return;
  }
  if (url.pathname.startsWith('/node_modules/three/build/')) {
    const name = url.pathname.slice('/node_modules/three/build/'.length);
    if (!/^[\w.-]+\.js$/.test(name)) { res.writeHead(404).end(); return; }
    res.setHeader('content-type', 'text/javascript'); res.end(awaitlessRead(resolve(root, 'node_modules/three/build', name))); return;
  }
  res.setHeader('content-type', 'text/html'); res.end(html);
});
function awaitlessRead(path) { return requireRead(path); }
import { readFileSync as requireRead } from 'node:fs';
server.listen(0, '127.0.0.1'); await once(server, 'listening');
const browser = await chromium.launch({ channel: 'chrome', headless: false, args: ['--window-size=1920,1080'] });
 
try {
  const pages=[]; const browserErrors=[];
  for(let i=0;i<parallel;i++){
    const page=await browser.newPage({viewport:{width:1920,height:1080},deviceScaleFactor:1});
    page.on('pageerror',error=>browserErrors.push(error.message)); page.on('console',message=>{if(message.type()==='error')browserErrors.push(message.text())});
    await page.goto(`http://127.0.0.1:${server.address().port}/capture`,{waitUntil:'load'});
    try{await page.waitForFunction(()=>window.captureInfo&&window.renderSvg,null,{timeout:10000});}
    catch{throw new Error(`WebGL page did not initialize: ${browserErrors.join(' | ')}`);}
    pages.push(page);
  }
  const gpu=await pages[0].evaluate(()=>window.captureInfo);
  if(!/Apple|Metal/i.test(`${gpu.vendor} ${gpu.renderer}`)||/swiftshader|software|llvmpipe/i.test(gpu.renderer))throw new Error(`GPU gate failed; refusing software capture: ${JSON.stringify(gpu)}`);
  const results=[];
  for(let run=0;run<repeat;run++) {
    const passOutput=repeat===1 ? output : output.replace(/\.mp4$/i,`${run===0?'-cold':`-warm-${String(run).padStart(2,'0')}`}.mp4`);
    currentOutputPath=passOutput;
    nextRawFrame=start; pendingRawFrames.clear();
    const inputArgs=transfer==='raw'?['-f','rawvideo','-pixel_format','rgba','-video_size','1920x1080','-framerate','24','-i','pipe:0']:['-f','image2pipe','-framerate','24','-vcodec','png','-i','pipe:0'];
    ffmpeg = spawn(ffmpegPath, ['-hide_banner','-loglevel','error','-y',...inputArgs,'-an','-c:v','h264_videotoolbox','-b:v','16M','-pix_fmt','yuv420p','-movflags','+faststart',passOutput], { stdio:['pipe','ignore','pipe'], shell:false });
    const stderr=[]; ffmpeg.stderr.on('data',d=>stderr.push(d.toString()));
    const started=performance.now();
    let peakProcessRss=process.memoryUsage().rss;
    const stages={svg_ms:0,image_decode_ms:0,draw_submit_ms:0,readback_ms:0,http_transfer_ms:0,cdp_transfer_ms:0,ffmpeg_write_ms:0};
    for(let frame=start;frame<end;frame+=parallel){
      peakProcessRss=Math.max(peakProcessRss,process.memoryUsage().rss);
      if(parallel===1){
        const svgStarted=performance.now(); const svg=renderFrameSvg(frame); stages.svg_ms+=performance.now()-svgStarted;
        const measured=await pages[0].evaluate(async ({markup,frameNumber})=>{
          const rendered=await window.renderSvg(markup); const sendStarted=performance.now();
          const endpoint=rendered.pixels instanceof Uint8Array?`/frame?frame=${frameNumber}`:'/frame';
          const response=await fetch(endpoint,{method:'POST',body:rendered.pixels});
          if(!response.ok)throw new Error(`Frame transfer failed (${response.status}): ${await response.text()}`);
          return {image_decode_ms:rendered.imageDecodeMs,draw_submit_ms:rendered.drawSubmitMs,readback_ms:rendered.readbackMs,http_transfer_ms:performance.now()-sendStarted,ffmpeg_write_ms:Number(response.headers.get('x-ffmpeg-write-ms'))};
        },{markup:svg,frameNumber:frame});
        stages.image_decode_ms+=measured.image_decode_ms;stages.draw_submit_ms+=measured.draw_submit_ms;stages.readback_ms+=measured.readback_ms;stages.http_transfer_ms+=measured.http_transfer_ms;stages.ffmpeg_write_ms+=measured.ffmpeg_write_ms;
        continue;
      }
      const batch=pages.map((page,index)=>({page,frame:frame+index})).filter(item=>item.frame<end).map(item=>{
        const svgStarted=performance.now(); const svg=renderFrameSvg(item.frame); stages.svg_ms+=performance.now()-svgStarted;
        return {...item,svg};
      });
      if(transfer==='raw'){
        const measured=await Promise.all(batch.map(({page,frame:frameNumber,svg})=>page.evaluate(async ({markup,frameNumber})=>{
          const rendered=await window.renderSvg(markup); const sendStarted=performance.now();
          const response=await fetch(`/frame?frame=${frameNumber}`,{method:'POST',body:rendered.pixels});
          if(!response.ok)throw new Error(`Frame transfer failed (${response.status}): ${await response.text()}`);
          return {image_decode_ms:rendered.imageDecodeMs,draw_submit_ms:rendered.drawSubmitMs,readback_ms:rendered.readbackMs,http_transfer_ms:performance.now()-sendStarted,ffmpeg_write_ms:Number(response.headers.get('x-ffmpeg-write-ms'))};
        },{markup:svg,frameNumber})));
        for(const item of measured){stages.image_decode_ms+=item.image_decode_ms;stages.draw_submit_ms+=item.draw_submit_ms;stages.readback_ms+=item.readback_ms;stages.http_transfer_ms+=item.http_transfer_ms;stages.ffmpeg_write_ms+=item.ffmpeg_write_ms;}
        continue;
      }
      const measured=await Promise.all(batch.map(({page,frame:frameNumber,svg})=>page.evaluate(async markup=>{
        const rendered=await window.renderSvg(markup);
        const bytes=rendered.pixels instanceof Uint8Array ? rendered.pixels : new Uint8Array(await rendered.pixels.arrayBuffer()); let binary='';
        for(let offset=0;offset<bytes.length;offset+=0x8000)binary+=String.fromCharCode(...bytes.subarray(offset,Math.min(offset+0x8000,bytes.length)));
        return {pixels_base64:btoa(binary),image_decode_ms:rendered.imageDecodeMs,draw_submit_ms:rendered.drawSubmitMs,readback_ms:rendered.readbackMs};
      },svg)));
      for(let index=0;index<measured.length;index++){
        const item=measured[index];
        stages.image_decode_ms+=item.image_decode_ms; stages.draw_submit_ms+=item.draw_submit_ms; stages.readback_ms+=item.readback_ms;
        const transferStarted=performance.now(); const pixels=Buffer.from(item.pixels_base64,'base64'); stages.cdp_transfer_ms+=performance.now()-transferStarted;
        const writeStarted=performance.now();
        if(!ffmpeg.stdin.write(pixels))await once(ffmpeg.stdin,'drain');
        stages.ffmpeg_write_ms+=performance.now()-writeStarted;
      }
    }
    ffmpeg.stdin.end(); const [code]=await once(ffmpeg,'close');
    if (code!==0) throw new Error(`FFmpeg failed (${code}): ${stderr.join('').slice(-4000)}`);
    const seconds=(performance.now()-started)/1000;
    results.push({output:passOutput,seconds,fps:(end-start)/seconds,peak_node_rss_mib:Math.round(peakProcessRss/1048576),stage_total_ms:Object.fromEntries(Object.entries(stages).map(([key,value])=>[key,Number(value.toFixed(1))]))});
    currentOutputPath=null;
    ffmpeg=null;
  }
  if(browserErrors.length)throw new Error(`Browser errors: ${browserErrors.join(' | ')}`);
  console.log(JSON.stringify({ start_frame:start,end_frame:end,frames_per_pass:end-start,parallel_contexts:parallel,passes:results,gpu,readback:transfer==='raw'?'WebGL2 asynchronous PBO/fence':'Chromium PNG canvas capture',transfer,encoder:'h264_videotoolbox',pixel_path:`SVG -> Chromium image raster -> Three.js WebGL -> ${transfer==='raw'?'RGBA8 bounded pipe':'lossless PNG bounded pipe'} -> VideoToolbox` },null,2));
} finally { if(ffmpeg && ffmpeg.exitCode===null){ffmpeg.stdin.destroy();ffmpeg.kill('SIGTERM')} if(currentOutputPath)rmSync(currentOutputPath,{force:true});await browser.close();server.close(); }
