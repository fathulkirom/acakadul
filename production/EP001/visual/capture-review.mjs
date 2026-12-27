import { createServer } from 'node:http';
import { spawn } from 'node:child_process';
import { once } from 'node:events';
import { resolve, dirname } from 'node:path';
import { existsSync, mkdirSync } from 'node:fs';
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
const output = resolve(option('--out', `/tmp/acakadul-review-${start}-${end}.mp4`));
mkdirSync(dirname(output),{recursive:true});
const ffmpegPath = process.env.PATH.split(':').map((p)=>resolve(p,'ffmpeg')).find(existsSync);
if (!ffmpegPath) throw new Error('FFmpeg is not present on PATH');
if (!Number.isInteger(start) || !Number.isInteger(end) || end <= start || !Number.isInteger(repeat) || repeat < 1) throw new Error('Expected a valid half-open frame range and repeat count');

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
scene.add(new THREE.Mesh(geometry,material));
const target = new THREE.WebGLRenderTarget(1920,1080,{ format:THREE.RGBAFormat, type:THREE.UnsignedByteType, depthBuffer:false, stencilBuffer:false });
const gl=renderer.getContext(), ext=gl.getExtension('WEBGL_debug_renderer_info');
window.captureInfo={ vendor: ext ? gl.getParameter(ext.UNMASKED_VENDOR_WEBGL) : gl.getParameter(gl.VENDOR), renderer: ext ? gl.getParameter(ext.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER), version:gl.getParameter(gl.VERSION), three:THREE.REVISION };
window.renderSvg=async (svg)=>{
 const blob=new Blob([svg],{type:'image/svg+xml'}); const url=URL.createObjectURL(blob); const image=new Image();
 await new Promise((ok,bad)=>{image.onload=ok;image.onerror=bad;image.src=url}); URL.revokeObjectURL(url);
 const texture=new THREE.Texture(image); texture.colorSpace=THREE.SRGBColorSpace; texture.needsUpdate=true;
 material.map=texture; material.needsUpdate=true; renderer.setRenderTarget(target); renderer.render(scene,camera);
 const pixels=new Uint8Array(1920*1080*4); renderer.readRenderTargetPixels(target,0,0,1920,1080,pixels);
 const row=1920*4, flipped=new Uint8Array(pixels.length); for(let y=0;y<1080;y++) flipped.set(pixels.subarray(y*row,(y+1)*row),(1079-y)*row);
 texture.dispose(); URL.revokeObjectURL(url); return flipped;
};
</script>`;
let ffmpeg;
const server = createServer(async (req, res) => {
  const url = new URL(req.url, 'http://127.0.0.1');
  if (url.pathname === '/frame' && req.method === 'POST') {
    try {
      const chunks=[]; let length=0;
      for await (const chunk of req) { length+=chunk.length; if(length>1920*1080*4) throw new Error('Oversized RGBA frame'); chunks.push(chunk); }
      if(length!==1920*1080*4 || !ffmpeg || ffmpeg.stdin.destroyed) throw new Error(`Invalid frame transfer: ${length} bytes`);
      if(!ffmpeg.stdin.write(Buffer.concat(chunks,length))) await once(ffmpeg.stdin,'drain');
      res.writeHead(204).end();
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
  const page = await browser.newPage({ viewport: { width:1920,height:1080 }, deviceScaleFactor:1 });
  const browserErrors=[]; page.on('pageerror', error=>browserErrors.push(error.message)); page.on('console', message=>{if(message.type()==='error') browserErrors.push(message.text())});
  await page.goto(`http://127.0.0.1:${server.address().port}/capture`, { waitUntil:'load' });
  try { await page.waitForFunction(() => window.captureInfo && window.renderSvg, null, { timeout:10000 }); }
  catch { throw new Error(`WebGL page did not initialize: ${browserErrors.join(' | ')}`); }
  const gpu = await page.evaluate(() => window.captureInfo);
  if (!/Apple|Metal/i.test(`${gpu.vendor} ${gpu.renderer}`) || /swiftshader|software|llvmpipe/i.test(gpu.renderer)) throw new Error(`GPU gate failed; refusing software capture: ${JSON.stringify(gpu)}`);
  const results=[];
  for(let run=0;run<repeat;run++) {
    const passOutput=repeat===1 ? output : output.replace(/\.mp4$/i,`${run===0?'-cold':`-warm-${String(run).padStart(2,'0')}`}.mp4`);
    ffmpeg = spawn(ffmpegPath, ['-hide_banner','-loglevel','error','-y','-f','rawvideo','-pixel_format','rgba','-video_size','1920x1080','-framerate','24','-i','pipe:0','-an','-c:v','h264_videotoolbox','-b:v','16M','-pix_fmt','yuv420p','-movflags','+faststart',passOutput], { stdio:['pipe','ignore','pipe'], shell:false });
    const stderr=[]; ffmpeg.stderr.on('data',d=>stderr.push(d.toString()));
    const started=performance.now();
    let peakProcessRss=process.memoryUsage().rss;
    for (let frame=start; frame<end; frame++) {
      peakProcessRss=Math.max(peakProcessRss,process.memoryUsage().rss);
      const svg=renderFrameSvg(frame);
      await page.evaluate(async markup => {
        const pixels=await window.renderSvg(markup);
        const response=await fetch('/frame',{method:'POST',body:pixels});
        if(!response.ok) throw new Error(`RGBA transfer failed (${response.status}): ${await response.text()}`);
      },svg);
    }
    ffmpeg.stdin.end(); const [code]=await once(ffmpeg,'close');
    if (code!==0) throw new Error(`FFmpeg failed (${code}): ${stderr.join('').slice(-4000)}`);
    const seconds=(performance.now()-started)/1000;
    results.push({output:passOutput,seconds,fps:(end-start)/seconds,peak_node_rss_mib:Math.round(peakProcessRss/1048576)});
    ffmpeg=null;
  }
  console.log(JSON.stringify({ start_frame:start,end_frame:end,frames_per_pass:end-start,passes:results,gpu,encoder:'h264_videotoolbox',pixel_path:'SVG -> Chromium image raster -> Three.js WebGL render/readback -> bounded FFmpeg stdin' },null,2));
} finally { if(ffmpeg && ffmpeg.exitCode===null){ffmpeg.stdin.destroy();ffmpeg.kill('SIGTERM')} await browser.close(); server.close(); }
