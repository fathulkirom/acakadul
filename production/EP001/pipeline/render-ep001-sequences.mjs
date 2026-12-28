import { spawn, spawnSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { createReadStream } from 'node:fs';
import { mkdir, readFile, rename, writeFile } from 'node:fs/promises';
import { homedir } from 'node:os';
import { dirname, join, relative, resolve, sep } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '../../..');
const timelinePath = resolve(root, 'production/EP001/TIMELINE.json');
const rendererPath = resolve(root, 'production/EP001/visual/render-frame.mjs');
const capturePath = resolve(root, 'production/EP001/visual/capture-review.mjs');
const lockPath = resolve(root, 'package-lock.json');

export function makeRenderPlan(timeline, outputDirectory) {
  return timeline.sequences.map((sequence) => ({
    id: sequence.id,
    title: sequence.title,
    start_frame: sequence.start_frame,
    end_frame: sequence.end_frame,
    expected_frames: sequence.end_frame - sequence.start_frame,
    output: join(outputDirectory, `sequence-${String(sequence.id).padStart(2, '0')}.mp4`),
  }));
}

export function renderIsAuthorized(timeline) {
  const tasks = new Map((timeline.production_queue?.tasks ?? []).map((task) => [task.id, task]));
  const workItems = [...tasks.values()].flatMap((task) => task.work_items ?? []);
  const benchmark = workItems.find((item) => item.id === 'P10.02');
  const settingsReview = workItems.find((item) => item.id === 'P10.03');
  return timeline.render?.full_render_authorized === true
    && timeline.production_queue?.authorized === true
    && tasks.get('P08')?.status === 'complete'
    && tasks.get('P09')?.status === 'complete'
    && tasks.get('P10')?.status === 'complete'
    && benchmark?.status === 'complete'
    && settingsReview?.status === 'complete'
    && workItems.find((item) => item.id === 'P11.01')?.status === 'complete';
}

export function requiredDiskFreeMiB(timeline) {
  const outputMiB = timeline.frame_count / timeline.fps * 16_000_000 / 8 / 1_048_576;
  return Math.ceil(outputMiB * 2 + 1024);
}

async function hashFile(path) {
  const hash = createHash('sha256');
  for await (const chunk of createReadStream(path)) hash.update(chunk);
  return hash.digest('hex');
}

async function fingerprint() {
  const timeline = JSON.parse(await readFile(timelinePath, 'utf8'));
  const visualSource = {
    render: {
      fps: timeline.render.fps,
      width: timeline.render.width,
      height: timeline.render.height,
      engine: timeline.render.engine,
      style: timeline.render.style,
      geometry: timeline.render.geometry,
    },
    sequences: timeline.sequences,
    subshots: timeline.subshots,
    cues: timeline.cues,
    audio: { audio_hz: timeline.audio_hz, speech: timeline.audio?.speech },
  };
  return createHash('sha256').update(JSON.stringify({
    visual_source: visualSource,
    renderer: await hashFile(rendererPath),
    sc01_revision: await hashFile(resolve(root, 'production/EP001/SC01_TIMELINE.json')),
    sc01_revision_loader: await hashFile(resolve(root, 'production/EP001/scene01.mjs')),
    capture: await hashFile(capturePath),
    package_lock: await hashFile(lockPath),
  })).digest('hex');
}

function probeVideo(path, expectedFrames) {
  const result = spawnSync(process.env.FFPROBE_PATH || 'ffprobe', [
    '-v', 'error', '-count_frames', '-select_streams', 'v:0',
    '-show_entries', 'stream=codec_name,width,height,avg_frame_rate,nb_read_frames',
    '-of', 'json', path,
  ], { encoding: 'utf8', shell: false });
  if (result.status !== 0) throw new Error(`ffprobe failed: ${result.stderr}`);
  const stream = JSON.parse(result.stdout).streams?.[0];
  if (stream?.codec_name !== 'h264' || stream.width !== 1920 || stream.height !== 1080
      || stream.avg_frame_rate !== '24/1' || Number(stream.nb_read_frames) !== expectedFrames) {
    throw new Error(`Sequence failed H.264/1920x1080/24fps/frame-count validation: ${JSON.stringify(stream)}`);
  }
  return {
    codec: stream.codec_name,
    width: stream.width,
    height: stream.height,
    frame_rate: stream.avg_frame_rate,
    decoded_frames: Number(stream.nb_read_frames),
  };
}

function atomicJson(path, value) {
  const temp = `${path}.${process.pid}.${Date.now()}.partial`;
  return writeFile(temp, `${JSON.stringify(value, null, 2)}\n`, { flag: 'wx' })
    .then(() => rename(temp, path));
}

function sampleResources(pid, outputDirectory) {
  const pressure = spawnSync('memory_pressure', ['-Q'], { encoding: 'utf8', timeout: 3000 });
  const freePercent = Number(/free percentage:\s*(\d+)%/i.exec(pressure.stdout ?? '')?.[1]);
  const swap = spawnSync('sysctl', ['vm.swapusage'], { encoding: 'utf8', timeout: 3000 });
  const swapMiB = Number(/used\s*=\s*([\d.]+)M/i.exec(swap.stdout ?? '')?.[1]);
  const ps = spawnSync('ps', ['-A', '-o', 'pid=,ppid=,rss=,%cpu='], { encoding: 'utf8', timeout: 3000 });
  const processes = (ps.stdout ?? '').trim().split('\n')
    .map((line) => line.trim().split(/\s+/).map(Number))
    .filter((row) => row.length === 4 && row.every(Number.isFinite));
  const children = new Map();
  for (const [childPid, parentPid, rss, cpu] of processes) {
    const group = children.get(parentPid) ?? [];
    group.push({ pid: childPid, rss, cpu });
    children.set(parentPid, group);
  }
  let rssKiB = 0;
  let cpuPercent = 0;
  const todo = [pid];
  const seen = new Set();
  const root = processes.find((row) => row[0] === pid);
  if (root) { rssKiB += root[2]; cpuPercent += root[3]; }
  while (todo.length) {
    const parent = todo.pop();
    if (seen.has(parent)) continue;
    seen.add(parent);
    for (const child of children.get(parent) ?? []) {
      rssKiB += child.rss;
      cpuPercent += child.cpu;
      todo.push(child.pid);
    }
  }
  const disk = spawnSync('df', ['-Pk', outputDirectory], { encoding: 'utf8', timeout: 3000 });
  const diskRow = (disk.stdout ?? '').trim().split('\n').at(-1)?.trim().split(/\s+/) ?? [];
  const freeDiskKiB = Number(diskRow[3]);
  return {
    sampled_at: new Date().toISOString(),
    memory_pressure_free_percent: Number.isFinite(freePercent) ? freePercent : null,
    swap_used_mib: Number.isFinite(swapMiB) ? swapMiB : null,
    capture_process_tree_rss_mib: Number((rssKiB / 1024).toFixed(1)),
    capture_process_tree_cpu_percent: Number(cpuPercent.toFixed(1)),
    output_volume_free_mib: Number.isFinite(freeDiskKiB) ? Number((freeDiskKiB / 1024).toFixed(1)) : null,
  };
}

function summarizeResources(samples) {
  const min = (key) => Math.min(...samples.map((row) => row[key]).filter(Number.isFinite));
  const max = (key) => Math.max(...samples.map((row) => row[key]).filter(Number.isFinite));
  return {
    interval_ms: 1000,
    samples,
    minimum_memory_pressure_free_percent: min('memory_pressure_free_percent'),
    maximum_swap_used_mib: max('swap_used_mib'),
    peak_capture_process_tree_rss_mib: max('capture_process_tree_rss_mib'),
    peak_capture_process_tree_cpu_percent: max('capture_process_tree_cpu_percent'),
    minimum_output_volume_free_mib: min('output_volume_free_mib'),
    gpu_resource_telemetry: 'unavailable through exposed Chromium/WebGL API',
  };
}

function captureSequence(plan, tempOutput, parallel, outputDirectory) {
  return new Promise((resolveCapture, rejectCapture) => {
    const child = spawn(process.execPath, [
      capturePath,
      '--start', String(plan.start_frame), '--end', String(plan.end_frame),
      '--repeat', '1', '--parallel', String(parallel), '--transfer', 'png', '--out', tempOutput,
    ], { cwd: root, stdio: ['ignore', 'pipe', 'pipe'], shell: false });
    let stdout = '';
    let stderr = '';
    const resourceSamples = [];
    const sample = () => resourceSamples.push(sampleResources(child.pid, outputDirectory));
    sample();
    const sampler = setInterval(sample, 1000);
    child.stdout.setEncoding('utf8');
    child.stderr.setEncoding('utf8');
    child.stdout.on('data', (chunk) => { stdout += chunk; });
    child.stderr.on('data', (chunk) => { stderr += chunk; });
    child.once('error', (error) => { clearInterval(sampler); rejectCapture(error); });
    child.once('close', (code) => {
      clearInterval(sampler);
      sample();
      if (code !== 0) rejectCapture(new Error(`Sequence ${plan.id} capture failed (${code}): ${stderr.slice(-4000)}`));
      else {
        try { resolveCapture({ capture: JSON.parse(stdout), resources: summarizeResources(resourceSamples) }); }
        catch (error) { rejectCapture(new Error(`Sequence ${plan.id} returned invalid capture evidence: ${error.message}`)); }
      }
    });
  });
}

async function verifiedCheckpoint(checkpointPath, plan, fingerprintValue) {
  try {
    const checkpoint = JSON.parse(await readFile(checkpointPath, 'utf8'));
    const row = checkpoint.sequences?.[String(plan.id)];
    if (checkpoint.source_fingerprint !== fingerprintValue || row?.status !== 'complete'
        || row.start_frame !== plan.start_frame || row.end_frame !== plan.end_frame
        || row.expected_frames !== plan.expected_frames || !row.sha256) return null;
    const outputPath = join(dirname(checkpointPath), row.file);
    if (row.file !== `sequence-${String(plan.id).padStart(2, '0')}.mp4`) return null;
    if ((await hashFile(outputPath)) !== row.sha256) return null;
    const probe = probeVideo(outputPath, plan.expected_frames);
    if (JSON.stringify(probe) !== JSON.stringify(row.probe)) return null;
    return row;
  } catch {
    return null;
  }
}

function parseArgs(args) {
  const options = { execute: false, parallel: 8, outputDirectory: join(homedir(), 'Documents/acakadul-macos/rendered/EP001') };
  for (let index = 0; index < args.length; index += 1) {
    const arg = args[index];
    if (arg === '--execute') options.execute = true;
    else if (arg === '--parallel') options.parallel = Number(args[++index]);
    else if (arg === '--out-dir') options.outputDirectory = resolve(args[++index]);
    else throw new Error(`Unsupported argument: ${arg}`);
  }
  if (!Number.isInteger(options.parallel) || options.parallel < 1 || options.parallel > 8) throw new Error('--parallel must be between 1 and 8');
  return options;
}

async function main() {
  const options = parseArgs(process.argv.slice(2));
  const timeline = JSON.parse(await readFile(timelinePath, 'utf8'));
  const outputDirectory = resolve(options.outputDirectory);
  const fromRepo = relative(root, outputDirectory);
  if (fromRepo === '' || (!fromRepo.startsWith(`..${sep}`) && fromRepo !== '..' && !fromRepo.startsWith(sep))) {
    throw new Error('Sequence media must be written outside the Git worktree');
  }
  const plan = makeRenderPlan(timeline, outputDirectory);
  const authorized = renderIsAuthorized(timeline);
  if (!options.execute) {
    console.log(JSON.stringify({ authorized, rendered: false, sequence_count: plan.length, plan }, null, 2));
    return;
  }
  if (!authorized) throw new Error('Full render is HOLD: explicit render flags, completed P08–P10/P10.02/P10.03, and completed P11.01 are required');
  if (plan.length !== 9 || plan[0].start_frame !== 0 || plan.at(-1).end_frame !== timeline.frame_count) throw new Error('Unexpected sequence plan; refusing render');

  await mkdir(outputDirectory, { recursive: true });
  const diskRequiredMiB = requiredDiskFreeMiB(timeline);
  const diskFreeMiB = sampleResources(process.pid, outputDirectory).output_volume_free_mib;
  if (!Number.isFinite(diskFreeMiB) || diskFreeMiB < diskRequiredMiB) {
    throw new Error(`Full render storage preflight failed: need ${diskRequiredMiB} MiB free, found ${diskFreeMiB} MiB`);
  }
  const checkpointPath = join(outputDirectory, 'checkpoint.json');
  const fingerprintValue = await fingerprint();
  let checkpoint;
  try { checkpoint = JSON.parse(await readFile(checkpointPath, 'utf8')); }
  catch { checkpoint = { schema_version: 1, source_fingerprint: fingerprintValue, sequences: {} }; }
  if (checkpoint.source_fingerprint !== fingerprintValue) checkpoint = { schema_version: 1, source_fingerprint: fingerprintValue, sequences: {} };
  checkpoint.render_preflight = { checked_at: new Date().toISOString(), output_volume_free_mib: diskFreeMiB, minimum_required_free_mib: diskRequiredMiB };

  for (const sequence of plan) {
    const reuse = await verifiedCheckpoint(checkpointPath, sequence, fingerprintValue);
    if (reuse) {
      checkpoint.sequences[String(sequence.id)] = reuse;
      console.log(`sequence ${sequence.id}: verified checkpoint reused`);
      continue;
    }
    const temporaryOutput = join(outputDirectory, `.sequence-${String(sequence.id).padStart(2, '0')}.${process.pid}.${Date.now()}.partial.mp4`);
    const { capture, resources } = await captureSequence(sequence, temporaryOutput, options.parallel, outputDirectory);
    const probe = probeVideo(temporaryOutput, sequence.expected_frames);
    const digest = await hashFile(temporaryOutput);
    await rename(temporaryOutput, sequence.output);
    const row = {
      status: 'complete',
      file: `sequence-${String(sequence.id).padStart(2, '0')}.mp4`,
      start_frame: sequence.start_frame,
      end_frame: sequence.end_frame,
      expected_frames: sequence.expected_frames,
      sha256: digest,
      probe,
      capture_gpu: capture.gpu,
      capture_encoder: capture.encoder,
      capture_seconds: capture.passes[0].seconds,
      resources,
    };
    checkpoint.sequences[String(sequence.id)] = row;
    checkpoint.source_fingerprint = fingerprintValue;
    await atomicJson(checkpointPath, checkpoint);
    console.log(`sequence ${sequence.id}: validated and checkpointed (${probe.decoded_frames} frames)`);
  }
  console.log(JSON.stringify({ complete: true, checkpoint: checkpointPath, source_fingerprint: fingerprintValue }, null, 2));
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  main().catch((error) => { console.error(error.message); process.exitCode = 1; });
}
