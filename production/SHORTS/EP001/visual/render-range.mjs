import { mkdir, readFile, writeFile } from 'node:fs/promises';
import path from 'node:path';
import os from 'node:os';
import crypto from 'node:crypto';
import { pathToFileURL } from 'node:url';
import { chromium } from 'playwright';
import { FRAME_COUNT, HEIGHT, WIDTH, renderShortFrameSvg } from './shorts-renderer.mjs';

function argsOf(argv) {
  const values = new Map();
  for (let i = 2; i < argv.length; i += 1) {
    const token = argv[i];
    if (!token.startsWith('--')) throw new Error(`Unexpected argument: ${token}`);
    const eq = token.indexOf('=');
    if (eq >= 0) values.set(token.slice(2, eq), token.slice(eq + 1));
    else if (argv[i + 1] && !argv[i + 1].startsWith('--')) values.set(token.slice(2), argv[++i]);
    else values.set(token.slice(2), 'true');
  }
  return values;
}

function pngDimensions(buffer) {
  if (buffer.length < 24 || buffer.subarray(0, 8).toString('hex') !== '89504e470d0a1a0a') return null;
  return { width: buffer.readUInt32BE(16), height: buffer.readUInt32BE(20) };
}

async function usablePng(file, width, height) {
  try {
    const data = await readFile(file);
    const dimensions = pngDimensions(data);
    return dimensions?.width === width && dimensions.height === height;
  } catch {
    return false;
  }
}

function defaultCacheRoot() {
  if (process.env.ACAKADUL_CACHE_DIR) return process.env.ACAKADUL_CACHE_DIR;
  if (process.env.LOCALAPPDATA) return path.join(process.env.LOCALAPPDATA, 'Temp', 'opencode', 'shorts-ep001');
  if (process.env.XDG_CACHE_HOME) return path.join(process.env.XDG_CACHE_HOME, 'acakadul', 'shorts-ep001');
  return path.join(os.homedir(), '.cache', 'acakadul', 'shorts-ep001');
}

export async function renderFrameRange({
  start = 0,
  end = FRAME_COUNT,
  outputDir = defaultCacheRoot(),
  width = WIDTH,
  height = HEIGHT,
  stride = 1,
  skipExisting = true,
} = {}) {
  for (const [label, value] of Object.entries({ start, end, width, height, stride })) {
    if (!Number.isInteger(value)) throw new TypeError(`${label} must be an integer`);
  }
  if (start < 0 || end > FRAME_COUNT || end <= start) throw new RangeError(`Frame range must be nonempty and inside [0, ${FRAME_COUNT})`);
  if (width <= 0 || height <= 0 || stride <= 0) throw new RangeError('Width, height and stride must be positive');

  const [rendererSource, timelineSource] = await Promise.all([
    readFile(new URL('./shorts-renderer.mjs', import.meta.url)),
    readFile(new URL('../audio/alignment/CUE_TIMELINE_DRAFT.json', import.meta.url)),
  ]);
  const rendererSha256 = crypto.createHash('sha256').update(rendererSource).digest('hex');
  const timelineSha256 = crypto.createHash('sha256').update(timelineSource).digest('hex');
  const cacheKey = crypto.createHash('sha256')
    .update(rendererSha256)
    .update(timelineSha256)
    .update(JSON.stringify({ width, height, fps: 24 }))
    .digest('hex')
    .slice(0, 20);
  const cacheDir = path.join(outputDir, cacheKey);
  await mkdir(cacheDir, { recursive: true });
  const manifestPath = path.join(cacheDir, 'render-manifest.json');
  const manifest = {
    schema_version: 1,
    cache_key: cacheKey,
    renderer_sha256: rendererSha256,
    timeline_sha256: timelineSha256,
    width,
    height,
    fps: 24,
    frame_format: 'PNG',
    frame_pattern: 'frame-<7-digit-index>.png',
  };
  try {
    const existing = JSON.parse(await readFile(manifestPath, 'utf8'));
    if (JSON.stringify(existing) !== JSON.stringify(manifest)) {
      throw new Error(`Render manifest mismatch at ${manifestPath}; refusing stale cache reuse`);
    }
  } catch (error) {
    if (error.code !== 'ENOENT') throw error;
    await writeFile(manifestPath, `${JSON.stringify(manifest, null, 2)}\n`, { flag: 'wx' });
  }

  const browser = await chromium.launch({
    headless: true,
    args: process.platform === 'win32'
      ? ['--use-gl=angle', '--use-angle=d3d11', '--enable-webgl', '--ignore-gpu-blocklist']
      : [],
  });
  try {
    const page = await browser.newPage({
      viewport: { width, height },
      deviceScaleFactor: 1,
      reducedMotion: 'reduce',
    });
    const webgl = await page.evaluate(() => {
      const canvas = document.createElement('canvas');
      const context = canvas.getContext('webgl2') ?? canvas.getContext('webgl');
      const extension = context?.getExtension('WEBGL_debug_renderer_info');
      return {
        available: Boolean(context),
        renderer: extension ? context.getParameter(extension.UNMASKED_RENDERER_WEBGL) : null,
      };
    });
    await page.setContent('<!doctype html><html><head><style>html,body{margin:0;width:100%;height:100%;overflow:hidden;background:#000}img{display:block;width:100%;height:100%;object-fit:fill}</style></head><body><img id="frame"></body></html>');
    const image = page.locator('#frame');
    const stats = { browser: browser.version(), webgl, cacheKey, outputDir: cacheDir, start, end, stride, width, height, rendered: 0, reused: 0, elapsedMs: 0 };
    const began = performance.now();

    for (let frame = start; frame < end; frame += stride) {
      const output = path.join(cacheDir, `frame-${String(frame).padStart(7, '0')}.png`);
      if (skipExisting && await usablePng(output, width, height)) {
        stats.reused += 1;
        continue;
      }
      const svg = renderShortFrameSvg(frame);
      await image.evaluate((node, data) => {
        node.src = `data:image/svg+xml;charset=utf-8,${encodeURIComponent(data)}`;
      }, svg);
      await image.evaluate((node) => node.decode());
      await page.screenshot({ path: output, type: 'png' });
      stats.rendered += 1;
    }
    stats.elapsedMs = Math.round(performance.now() - began);
    return stats;
  } finally {
    await browser.close();
  }
}

if (process.argv[1] && import.meta.url === pathToFileURL(path.resolve(process.argv[1])).href) {
  const options = argsOf(process.argv);
  const start = Number(options.get('start') ?? 0);
  const end = Number(options.get('end') ?? FRAME_COUNT);
  const scale = Number(options.get('scale') ?? 1);
  const stride = Number(options.get('stride') ?? 1);
  if (!Number.isFinite(scale) || scale <= 0 || scale > 1) throw new RangeError('--scale must be greater than 0 and no more than 1');
  if (options.has('frame-list')) {
    const frames = String(options.get('frame-list')).split(',').map(Number);
    if (!frames.length || frames.some((frame) => !Number.isInteger(frame) || frame < 0 || frame >= FRAME_COUNT)) {
      throw new RangeError('--frame-list must contain valid frame indexes');
    }
    const outputDir = options.get('out') ?? path.join(defaultCacheRoot(), 'review');
    const results = [];
    for (const frame of frames) {
      results.push(await renderFrameRange({
        start: frame,
        end: frame + 1,
        outputDir,
        width: Math.round(WIDTH * scale),
        height: Math.round(HEIGHT * scale),
      }));
    }
    console.log(JSON.stringify({ outputRoot: outputDir, frames, results }));
  } else {
    const outputDir = options.get('out') ?? defaultCacheRoot();
    const stats = await renderFrameRange({
      start,
      end,
      outputDir,
      width: Math.round(WIDTH * scale),
      height: Math.round(HEIGHT * scale),
      stride,
      skipExisting: options.get('skip-existing') !== 'false',
    });
    console.log(JSON.stringify({ outputDir, ...stats }));
  }
}
