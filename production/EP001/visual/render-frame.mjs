import baselineTimeline from '../TIMELINE.json' with { type: 'json' };
import { scene01Timeline, scene01Cue } from '../scene01.mjs';
const timeline = scene01Timeline(baselineTimeline);

const WIDTH = 1920;
const HEIGHT = 1080;
const actors = {
  DAMAR: { shirt: '#42647c', shade: '#29485d', pants: '#383d43', skin: '#a96f52', hair: '#252526', watch: true, belly: true, bodyWidth: 1.08, faceShape: 'broad', eyeGap: 27, hairStyle: 'side-part', collar: 'polo' },
  RATIH: { shirt: '#d7c7ac', shade: '#ad987b', pants: '#453b3b', skin: '#b77b5e', hair: '#783e4d', hijab: true, bodyWidth: .95, faceShape: 'oval', eyeGap: 26, collar: 'soft' },
  RIAN: { shirt: '#65866a', shade: '#46634c', pants: '#525b60', skin: '#ad7454', hair: '#29282a', shorts: true, bodyWidth: .91, faceShape: 'long', eyeGap: 25, hairStyle: 'uneven-fringe', collar: 'open' },
  JOKO: { shirt: '#80634f', shade: '#604a3c', pants: '#403b34', skin: '#a86c50', hair: '#39322d', apron: true, stocky: true, bodyWidth: 1.13, faceShape: 'round', eyeGap: 28, hairStyle: 'receding', collar: 'work' },
  RT: { shirt: '#c8b99a', shade: '#a09176', pants: '#4d5046', skin: '#a96e50', hair: '#33302c', bodyWidth: 1.02, faceShape: 'square', eyeGap: 26, hairStyle: 'neat', collar: 'button' },
  NISA: { shirt: '#a9b9c6', shade: '#7f98a8', pants: '#30343b', skin: '#bf896b', hair: '#29272b', bodyWidth: .92, faceShape: 'soft', eyeGap: 27, hairStyle: 'shoulder', collar: 'soft' },
  WARGA01: { shirt: '#9b6550', shade: '#754938', pants: '#4b473f', skin: '#af7758', hair: '#2c2927' },
  WARGA02: { shirt: '#687b7b', shade: '#465b5b', pants: '#45433c', skin: '#bd8665', hair: '#342b28' },
  WARGA03: { shirt: '#a08a62', shade: '#756446', pants: '#4b483d', skin: '#a86f51', hair: '#332d29' },
  WARGA04: { shirt: '#9c7478', shade: '#704f56', pants: '#51463f', skin: '#be8868', hair: '#352d30' },
  INSPECTOR: { shirt: '#777c80', shade: '#555b60', pants: '#373b3c', skin: '#ac7659', hair: '#2c2b2b' },
  TOW_OPERATOR: { shirt: '#4f615f', shade: '#354644', pants: '#343a38', skin: '#a86f51', hair: '#302c29' },
};

const palettes = {
  gang: { sky: '#a9c0c1', far: '#71877d', road: '#59615a', wall: '#cdb99b', trim: '#51483d', glow: '#f1ca91' },
  warung: { sky: '#8ca39b', far: '#526657', road: '#544a3d', wall: '#b98961', trim: '#46382e', glow: '#edbd76' },
  dining: { sky: '#19282e', far: '#243238', road: '#8d735b', wall: '#c7b394', trim: '#594a3a', glow: '#f3c176' },
  neighborhood: { sky: '#a7bcae', far: '#768b73', road: '#555f55', wall: '#cbb697', trim: '#54483a', glow: '#eec78d' },
  event: { sky: '#c8a675', far: '#77816b', road: '#625748', wall: '#c6a477', trim: '#5d4c3b', glow: '#f4d193' },
};

const plateById = new Map(timeline.asset_manifest.plates.map((plate) => [plate.id, plate]));
const cuesByStart = [...timeline.cues].sort((a, b) => a.start_frame - b.start_frame);
const speechBySlotStart = new Map(timeline.audio.speech.map((cue) => [cue.slot_start_sample, cue]));

function esc(text) {
  return String(text).replaceAll('&', '&amp;').replaceAll('<', '&lt;').replaceAll('>', '&gt;').replaceAll('"', '&quot;').replaceAll("'", '&apos;');
}

function clamp01(value) {
  return Math.max(0, Math.min(1, value));
}

function smoothstep(value) {
  const t = clamp01(value);
  return t * t * (3 - 2 * t);
}

function findContaining(rows, frame) {
  let low = 0;
  let high = rows.length - 1;
  while (low <= high) {
    const mid = (low + high) >> 1;
    const row = rows[mid];
    if (frame < row.start_frame) high = mid - 1;
    else if (frame >= row.end_frame) low = mid + 1;
    else return row;
  }
  return null;
}

export function visemeAtFrame(frame, speechCue) {
  if (!speechCue || !Array.isArray(speechCue.phonemes)) return 'REST';
  const samplesPerFrame = timeline.audio_hz / timeline.fps;
  const sample = frame * samplesPerFrame + samplesPerFrame / 2;
  const phoneme = speechCue.phonemes.find((item) =>
    Number.isInteger(item.start_sample)
    && Number.isInteger(item.end_sample)
    && item.start_sample <= sample
    && sample < item.end_sample);
  if (!phoneme) return 'REST';
  const measuredViseme = String(phoneme.viseme ?? '').toUpperCase();
  if (['MBP', 'FV', 'SZ', 'A', 'I', 'U', 'O', 'E', 'REST'].includes(measuredViseme)) return measuredViseme;
  const label = String(phoneme.phoneme ?? phoneme.label ?? '').toLowerCase();
  if (/^(m|b|p)$/.test(label)) return 'MBP';
  if (/^(f|v)$/.test(label)) return 'FV';
  if (/^(s|z|sy|sh|c|j|ch)$/.test(label)) return 'SZ';
  if (/^a/.test(label)) return 'A';
  if (/^i/.test(label)) return 'I';
  if (/^u/.test(label)) return 'U';
  if (/^o/.test(label)) return 'O';
  if (/^(e|ə|schwa)/.test(label)) return 'E';
  return 'REST';
}

export function gestureForActor(staging, actorId, castCount = 1, frame = 0) {
  const text = String(staging ?? '');
  if (!/\b(?:gesture|knocks?|open[- ]hand(?:ed)?|offers? help|palm[- ]up|hand emphasis|waves?|beckons?)\b/i.test(text)) return false;
  const hasContactAction = /\b(?:grip|contact|transfer|lift|carry|insert|support|holds?|handoff|hand[- ]off)\w*\b/i.test(text);
  if (hasContactAction) {
    const contactFrame = text.match(/\b(?:grip|contact|transfer|lift|carry|insert|support|holds?|handoff|hand[- ]off)\w*\b[^.;]{0,48}?\bF(\d+)\b/i)?.[1];
    if (!contactFrame || frame >= Number(contactFrame) - 6) return false;
  }
  const labels = {
    DAMAR: 'Damar', RATIH: 'Ratih', RIAN: 'Rian', JOKO: 'Joko', RT: 'RT', NISA: 'Nisa',
    WARGA01: 'Warga 01', WARGA02: 'Warga 02', WARGA03: 'Warga 03', WARGA04: 'Warga 04',
  };
  const label = labels[actorId] ?? actorId;
  const escaped = label.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
  return new RegExp(`\\b${escaped}\\b`, 'i').test(text) || castCount === 1;
}

export function stagingEvents(staging) {
  const events = [];
  const pattern = /([^,;]*?)\bF(\d+)\b/gi;
  for (const match of String(staging ?? '').matchAll(pattern)) {
    events.push({ label: match[1].trim(), frame: Number(match[2]) });
  }
  return events;
}

function eventFrame(staging, labelPattern) {
  return stagingEvents(staging).find((event) => labelPattern.test(event.label))?.frame ?? null;
}

function eventProgress(frame, startFrame, endFrame) {
  if (startFrame === null || endFrame === null || endFrame <= startFrame || frame < startFrame) return 0;
  return smoothstep((frame - startFrame) / (endFrame - startFrame));
}

function actorForPlate(shot, plate, cue) {
  if (Array.isArray(shot.visual_2d.cast_override)) return shot.visual_2d.cast_override;
  const available = plate.cast_candidates ?? [];
  if (!available.length) return [];
  if (shot.id === 'SH014.01') return ['DAMAR', 'JOKO', 'RIAN', 'RT'];
  const speaking = cue?.speaker?.toUpperCase().replaceAll(' ', '');
  if (shot.visual_2d.framing === 'insert') return [];
  if (shot.visual_2d.framing === 'wide') return available.slice(0, 6);
  const speaker = speaking && !speaking.includes('VO') && available.includes(speaking) ? speaking : null;
  const single = /_(DAMAR|RATIH|RIAN|JOKO|RT|NISA|WARGA0[1-4])$/.exec(plate.id)?.[1];
  if (shot.visual_2d.framing === 'close') {
    if (speaker) return [speaker];
    if (single && available.includes(single)) return [single];
    return available.slice(0, 1);
  }
  if (speaker) return [speaker, ...available.filter((id) => id !== speaker)].slice(0, 2);
  if (single && available.includes(single)) return [single];
  if (available.length > 2) return available.slice(0, 2);
  return available;
}

function actorPosition(id, family, framing, index, count) {
  if (family === 'warung' && framing === 'wide' && count > 4) return 360 + index * 240;
  if (family === 'warung' && framing === 'medium' && count === 4) return 430 + index * 350;
  const lanes = {
    gang: { DAMAR: 760, RATIH: 1280, RIAN: 1190, JOKO: 850, RT: 1060, NISA: 1390, WARGA01: 430, WARGA02: 1490, WARGA03: 640, WARGA04: 1300, INSPECTOR: 1020, TOW_OPERATOR: 1510 },
    warung: { DAMAR: 720, RATIH: 1320, RIAN: 1260, JOKO: 1040, RT: 1500, NISA: 1300, WARGA01: 1530, WARGA02: 1660, WARGA03: 1410, WARGA04: 1600 },
    dining: { DAMAR: 700, RATIH: 1280, RIAN: 1350, JOKO: 1040, RT: 1460, NISA: 1510 },
    event: { DAMAR: 860, RATIH: 1390, RIAN: 1190, JOKO: 1000, RT: 1080, NISA: 1410, WARGA01: 560, WARGA02: 820, WARGA03: 1330, WARGA04: 1570 },
    neighborhood: { DAMAR: 760, RATIH: 1280, RIAN: 1190, JOKO: 850, RT: 1060, NISA: 1390, WARGA01: 430, WARGA02: 1490, WARGA03: 640, WARGA04: 1300 },
  };
  if (count === 1 && framing !== 'wide') return 990;
  const fallback = 960 + (index - (count - 1) / 2) * (framing === 'wide' ? 250 : 210);
  return lanes[family]?.[id] ?? fallback;
}

function dayState(frame) {
  if (frame >= 8928 && frame < 9120) return 'night';
  if (frame >= 9120 && frame < 10920) return 'morning';
  if (frame >= 10920 && frame < 12240) return 'event';
  if (frame >= 4080 && frame < 5760) return 'night-interior';
  if (frame >= 2640 && frame < 4080) return 'day';
  return 'morning';
}

function house(x, y, width, body, roof, windows = true) {
  return `<g transform="translate(${x} ${y})">
    <path d="M0 105 L${width * .5} 4 L${width} 105 V330 H0Z" fill="${body}" stroke="#57483b" stroke-width="7"/>
    <path d="M-22 110 L${width * .5} -16 L${width + 22} 110 L${width} 120 L${width * .5} 24 L0 120Z" fill="${roof}" stroke="#483b31" stroke-width="7"/>
    ${windows ? `<path d="M${width * .16} 164 h68 v84 h-68Z M${width * .7} 164 h68 v84 h-68Z" fill="#6a8986" stroke="#54483c" stroke-width="7"/><path d="M${width * .16 + 34} 164v84 M${width * .7 + 34} 164v84" stroke="#c9b99c" stroke-width="4"/>` : ''}
    <path d="M${width * .43} 211 h70 v119 h-70Z" fill="#73553d" stroke="#4b3c31" stroke-width="6"/>
  </g>`;
}

function tree(x, y, scale = 1, seed = 0, phase = 0) {
  const leaves = ['#496b52', '#5d795a', '#718361', '#405e4a'];
  const sway = Math.sin(phase * .75 + seed) * 2.6;
  return `<g transform="translate(${x} ${y}) scale(${scale})">
    <path d="M0 0 Q-8 -68 2 -176 L22 -278 M2 -152 L-58 -238 M8 -183 L70 -252" fill="none" stroke="#504437" stroke-width="20" stroke-linecap="round"/>
    ${Array.from({ length: 8 }, (_, i) => {
      const angle = seed * 19 + i * 45 + sway;
      const cx = Math.cos(angle * Math.PI / 180) * (44 + (i % 3) * 18);
      const cy = -230 + Math.sin(angle * Math.PI / 180) * 44;
      return `<ellipse cx="${cx}" cy="${cy}" rx="52" ry="25" transform="rotate(${angle} ${cx} ${cy})" fill="${leaves[(i + seed) % leaves.length]}"/>`;
    }).join('')}
  </g>`;
}

function fence() {
  return `<g fill="none" stroke="#433e35" stroke-linecap="round">
    <path d="M0 592 H1920 M0 663 H1920" stroke-width="15"/>
    ${Array.from({ length: 18 }, (_, i) => `<path d="M${i * 116 + 30} 566 V690" stroke-width="9"/>`).join('')}
  </g>`;
}

function openCarportGate() {
  return `<g data-set="open-carport-gate" fill="none" stroke="#433e35" stroke-linecap="round"><path d="M0 592H480 M1440 592H1920 M0 663H480 M1440 663H1920" stroke-width="15"/><path d="M30 566V690 M146 566V690 M262 566V690 M378 566V690 M480 566V690 M1440 566V690 M1548 566V690 M1664 566V690 M1780 566V690 M1896 566V690" stroke-width="9"/><path d="M480 592l-70 29 70 42m960-71 70 29-70 42" stroke-width="10" opacity=".85"/></g>`;
}

function helmetGraphic(x, y, state, owner = 'DAMAR', scale = 1) {
  return `<g data-prop="helmet" data-state="${state}" data-owner="${owner}" transform="translate(${x.toFixed(2)} ${y.toFixed(2)}) scale(${scale.toFixed(3)})"><path d="M-34 11q-2-39 31-46 34 1 39 34l-5 14Z" fill="#262d30" stroke="#151b1d" stroke-width="6"/><path d="M4-26q20 2 27 18L13-3" fill="none" stroke="#8b9690" stroke-width="4" stroke-linecap="round"/><path d="M-24 8h48" stroke="#596663" stroke-width="4"/></g>`;
}

function neighborhood(family, frame, plateId = '') {
  const isDining = family === 'dining';
  const isWarung = family === 'warung';
  const isEvent = family === 'event';
  const isNight = dayState(frame).startsWith('night');
  const diningExitOpen = plateId === 'DINING_WIDE' && frame >= 4512 && frame < 4608;
  const diningDoorOpen = diningExitOpen ? smoothstep((frame - 4518) / 42) : 0;
  const diningDoorPanel = `<g transform="translate(1496 0) scale(${(1 - .92 * diningDoorOpen).toFixed(3)} 1) translate(-1496 0)"><path d="M1496 696V397h242v299Z" fill="#735840" stroke="#41352b" stroke-width="8"/><circle cx="1707" cy="548" r="8" fill="#d0bb8d"/></g>`;
  const sky = isDining ? '#17242b' : isNight ? '#26323a' : palettes[family].sky;
  const houses = isDining
    ? `<rect y="436" width="1920" height="644" fill="#8b725c"/><path d="M0 438 H1920" stroke="#d8c5a4" stroke-width="12"/><rect x="1245" y="126" width="425" height="320" fill="#263840" stroke="#dbc59e" stroke-width="18"/><path d="M1457 142V429 M1262 286H1653" stroke="#cbb28e" stroke-width="8"/><rect x="198" y="174" width="224" height="126" rx="6" fill="#544c42"/><circle cx="310" cy="238" r="48" fill="#d8c397" stroke="#4b4135" stroke-width="8"/><path d="M310 238v-32m0 32 25 13" stroke="#413a33" stroke-width="6" stroke-linecap="round"/><g data-set="dining-bedroom-door" data-state="${diningDoorOpen > .98 ? 'open' : diningDoorOpen > .01 ? 'opening' : 'closed'}"><path d="M1430 700V382q0-48 48-48h284q48 0 48 48v318" fill="#564839" stroke="#3e342b" stroke-width="18"/><path d="M1453 698V390q0-33 33-33h262q33 0 33 33v308Z" fill="#222e31" stroke="#c4ae87" stroke-width="10"/>${diningDoorPanel}</g>`
    : isWarung
      ? `${house(130, 205, 610, '#b88f69', '#594736')}${house(1490, 205, 500, '#c3a67f', '#544635')}<path d="M0 448H1920" stroke="#352d27" stroke-width="18"/>`
      : `${house(-40, 217, 690, '#cbb696', '#51483e')}${house(575, 198, 645, '#d1bb98', '#665442')}${house(1300, 212, 700, '#bea987', '#5b4a3c')}`;
  const ground = isDining ? '' : `<path d="M0 612 Q480 580 960 615 T1920 606 V1080H0Z" fill="${palettes[family].road}"/><path d="M0 730 Q480 704 960 733T1920 723 M0 930 Q480 904 960 934T1920 922" fill="none" stroke="#d2c09d" stroke-width="6" opacity=".23"/>`;
  const treeLayer = isDining ? '' : `${tree(150, 722, 1.02, 2, frame / 24)}${tree(1770, 723, .9, 5, frame / 24)}<path d="M0 300 Q430 354 830 290T1600 317T1920 296" fill="none" stroke="#393b36" stroke-width="6"/><path d="M0 319 Q430 373 830 309T1600 336T1920 315" fill="none" stroke="#2e3432" stroke-width="3"/>`;
  const warungFront = isWarung ? `<path d="M0 416 H1920 L1700 292 H145Z" fill="#72553a" stroke="#403329" stroke-width="13"/><path d="M112 427v492 M1775 427v492" stroke="#493a2e" stroke-width="19"/><rect x="0" y="495" width="1920" height="26" fill="#d0ae7d"/><g transform="translate(480 706)"><path d="M-258 0H258L228 40H-230Z" fill="#825638"/><path d="M-205 38v195m412-195v195" stroke="#49382c" stroke-width="20"/><rect x="-247" y="-10" width="494" height="28" rx="9" fill="#c09a6d"/></g><rect x="1325" y="550" width="320" height="182" rx="8" fill="#d9c99e" stroke="#83765f" stroke-width="8"/><path d="M1364 590h248m-248 37h248m-248 37h248" stroke="#b5a17d" stroke-width="8"/>` : '';
  const eventFront = isEvent ? `<path d="M260 486 L960 155 L1660 486Z" fill="#e2d8c4" opacity=".82" stroke="#705940" stroke-width="18"/><path d="M341 478v520m1238-520v520" stroke="#614d38" stroke-width="20"/>` : '';
  const warmLights = isDining ? `<circle cx="1100" cy="262" r="98" fill="#f3c176" opacity=".12"/><path d="M1095 0v155" stroke="#4d4034" stroke-width="8"/><path d="M1055 176q40-60 80 0q-40 52-80 0" fill="#edbc72" stroke="#6a5239" stroke-width="6"/>` : '';
  const diningFan = isDining ? `<g data-set="interior-wall-fan" transform="translate(680 250)"><path d="M0 0v-36" stroke="#4a443a" stroke-width="12"/><circle r="76" fill="#6f776f" stroke="#494b45" stroke-width="9"/><circle r="62" fill="#313b3b" stroke="#a2916f" stroke-width="5"/><g data-motion="fan-blades" transform="rotate(${(((frame - 4080) * 7) % 360).toFixed(1)})"><path d="M-12-8Q-28-78-8-141q14-13 28 0Q40-67 12-8Z M12 8Q78-28 141-8q13 14 0 28Q67 40 8 12Z M-8 12Q28 78 8 141q-14 13-28 0Q-40 67-12 8Z M-12 8Q-78 28-141 8q-13-14 0-28Q-67-40-8-12Z" fill="#a89b7d" stroke="#544e41" stroke-width="5"/><circle r="17" fill="#c8b891" stroke="#4b463c" stroke-width="5"/></g><path d="M-96 94h192" stroke="#4a443a" stroke-width="7" opacity=".55"/></g>` : '';
  const scene = {
    sky: `<rect width="1920" height="1080" fill="${sky}"/><circle cx="1507" cy="164" r="86" fill="${isNight ? '#dec99d' : '#f2cb90'}" opacity="${isNight ? '.2' : '.38'}"/>`,
    distant: `<path d="M0 368 Q230 300 460 350T920 340T1380 355T1920 326V626H0Z" fill="${palettes[family].far}"/>${treeLayer}`,
    buildings: houses,
    ground,
    setPieces: `${warungFront}${eventFront}${warmLights}${diningFan}`,
  };
  const gossipBackdrops = {
    GOSSIP_GATE: `<g data-set="gossip-gate-backdrop"><path d="M0 454H1920V670H0Z" fill="#aa9877" stroke="#57483b" stroke-width="10"/><path d="M0 474H1920m0 174H0" stroke="#d1bea0" stroke-width="12"/><rect x="540" y="472" width="815" height="180" fill="#697064" stroke="#403e34" stroke-width="12"/><path d="M580 485v154m64-154v154m64-154v154m64-154v154m64-154v154m64-154v154m64-154v154m64-154v154m64-154v154m64-154v154m64-154v154m64-154v154" stroke="#393c35" stroke-width="9"/><path d="M0 677H1920" stroke="#51473a" stroke-width="18"/></g>`,
    GOSSIP_TERRACE: `<g data-set="gossip-terrace-backdrop"><path d="M0 432H1920V666H0Z" fill="#c2aa88" stroke="#56493d" stroke-width="10"/><path d="M0 430L340 318H1570L1920 430Z" fill="#69533f" stroke="#40372e" stroke-width="12"/><path d="M0 571H1920m0 62H0" stroke="#584b3d" stroke-width="12"/><path d="M180 570v94m290-94v94m290-94v94m290-94v94m290-94v94m290-94v94m290-94v94" stroke="#70583f" stroke-width="8"/><g fill="#667956" stroke="#554736" stroke-width="7"><path d="M290 570q-46-96 0-134 46 38 0 134Zm0 0q-92-44-100 10 57 37 100-10Zm0 0q91-44 100 10-58 37-100-10Z"/><path d="M1600 570q-46-96 0-134 46 38 0 134Zm0 0q-92-44-100 10 57 37 100-10Zm0 0q91-44 100 10-58 37-100-10Z"/></g></g>`,
    GOSSIP_STREET: `<g data-set="gossip-street-backdrop"><path d="M0 440H630V667H0Z" fill="#b59671" stroke="#554638" stroke-width="10"/><path d="M0 440L280 320 630 440Z" fill="#514437" stroke="#40372e" stroke-width="10"/><path d="M55 488H560M56 530H560" stroke="#73634d" stroke-width="8"/><path d="M1120 330v363m-60-252h120m-95 18 70-54m-70 54 75 48" stroke="#4c463a" stroke-width="12"/><path d="M690 673l70-38m-10 65 75-41m-8 68 74-42" stroke="#d6c5a2" stroke-width="8" opacity=".65"/><rect x="1430" y="502" width="250" height="165" fill="#748275" stroke="#4d473b" stroke-width="9"/><path d="M1460 532h190m-190 40h190m-190 40h190" stroke="#b5a17d" stroke-width="6"/></g>`,
    GOSSIP_DOOR: `<g data-set="gossip-door-backdrop"><path d="M0 380H1920V700H0Z" fill="#c7b18e" stroke="#57483b" stroke-width="12"/><path d="M670 700V338Q670 277 734 277H1190Q1252 277 1252 338V700" fill="#594839" stroke="#44392f" stroke-width="22"/><path d="M708 686V354Q708 315 750 315H1172Q1214 315 1214 354V686Z" fill="#263434" stroke="#c8b58e" stroke-width="10"/><path d="M846 686V355H1090V686Z" fill="#77583f" stroke="#3f342b" stroke-width="10"/><circle cx="1060" cy="526" r="8" fill="#d3bd88"/><path d="M572 704H1352" stroke="#4a3b30" stroke-width="24"/><path d="M520 704v84m884-84v84" stroke="#514033" stroke-width="18"/></g>`,
  };
  if (gossipBackdrops[plateId]) scene.buildings = gossipBackdrops[plateId];
  return scene;
}

function eventFurniture() {
  const chairs = Array.from({ length: 4 }, (_, row) => Array.from({ length: 6 }, (_, column) => {
    const baseX = [475, 635, 795, 1125, 1285, 1445][column];
    const x = 960 + (baseX - 960) * (1 - row * .075);
    const y = 548 + row * 68;
    const scale = .26 + row * .04;
    const footY = y + 125 * scale;
    return `<g data-prop="event-chair" data-row="${row + 1}" data-column="${column + 1}" data-row-y="${y}" data-foot-y="${footY.toFixed(1)}" transform="translate(${x.toFixed(1)} ${y}) scale(${scale})"><ellipse cx="0" cy="130" rx="64" ry="13" fill="#111817" opacity=".16"/><path d="M-50 0v-116q0-14 14-14h72q14 0 14 14V0" fill="#786448" stroke="#493b2d" stroke-width="11"/><path d="M-61-5h122v18H-61Z" fill="#a48359" stroke="#493b2d" stroke-width="9"/><path d="M-50 13l-12 112m112-112 12 112" stroke="#4e4235" stroke-width="13" stroke-linecap="round"/><path d="M-54 8q54-10 108 0v12q-54 10-108 0Z" fill="#b59a70" stroke="#55442f" stroke-width="7"/></g>`;
  }).join('')).join('');
  return `<g data-set="event-seating">${chairs}<g data-set="center-aisle" data-clear-width="330"/><path data-prop="speaker-cable" data-route="east-perimeter" d="M1660 670C1712 704 1744 758 1752 820V940" fill="none" stroke="#252a28" stroke-width="11" stroke-linecap="round"/><path d="M1660 668C1712 702 1744 756 1752 818V936" fill="none" stroke="#8f805e" stroke-width="3" stroke-linecap="round"/><g data-prop="event-sound-system" transform="translate(1600 670)"><rect x="-65" y="-198" width="130" height="198" rx="9" fill="#282f31"/><circle cy="-130" r="42" fill="#141b1d" stroke="#9d8c6d" stroke-width="8"/><circle cy="-48" r="35" fill="#141b1d" stroke="#9d8c6d" stroke-width="8"/></g></g>`;
}

function sedan(x, y, scale = 1, progress = 0) {
  return `<g transform="translate(${x} ${y}) scale(${scale})"><ellipse cy="5" rx="324" ry="31" fill="#101716" opacity=".38"/><path d="M-315-70Q-286-112-208-125l80-54q19-14 53-14H89q42 0 77 34l77 27q56 12 83 48l-4 45H-313Z" fill="#6f8784" stroke="#29383a" stroke-width="8"/><path d="M-112-177q17-13 38-13h62v58h-188Zm108-13h86q31 4 53 33l44 25H-4Z" fill="#abc2bc" stroke="#405354" stroke-width="5"/><path d="M-292-79H294" stroke="#c7c0aa" stroke-width="5" opacity=".5"/>${[-211,210].map((cx) => `<g transform="rotate(${(progress * 360).toFixed(1)} ${cx} -43)"><circle cx="${cx}" cy="-43" r="49" fill="#202627"/><circle cx="${cx}" cy="-43" r="25" fill="#b5ac96"/><circle cx="${cx}" cy="-43" r="10" fill="#5c6662"/><path d="M${cx - 19}-43h38m-19-19v38" stroke="#68726d" stroke-width="4"/></g>`).join('')}<path d="M290-90l29 9v20h-28Z" fill="#f2bf77"/><path d="M-18-65h42v19h-42Z" fill="#354341"/></g>`;
}

function sedanDetail(plateId, x, y, scale, progress) {
  if (plateId === 'SEDAN_FRONT') {
    return `<g data-prop="sedan-front" transform="translate(${x} ${y}) scale(${scale})"><ellipse cy="5" rx="205" ry="30" fill="#101716" opacity=".38"/><path d="M-184-28q-7-85 42-132l61-64q26-23 81-23t81 23l61 64q49 47 42 132l-32 53h-304Z" fill="#6f8784" stroke="#29383a" stroke-width="9"/><path d="M-125-164q24-47 48-66 27-21 77-21t77 21q24 19 48 66Z" fill="#abc2bc" stroke="#405354" stroke-width="7"/><path d="M-168-47h336l-20 69h-296Z" fill="#455653" stroke="#29383a" stroke-width="7"/><path d="M-166-53l70 10-6 39h-72Zm332 0-70 10 6 39h72Z" fill="#f2bf77" stroke="#604c34" stroke-width="5"/><path d="M-117 17h234v19h-234Z" fill="#202a29"/><path d="M-74 49h148" stroke="#b7ad98" stroke-width="8"/>${[-141,141].map(cx=>`<circle cx="${cx}" cy="-20" r="25" fill="#202627"/>`).join('')}</g>`;
  }
  if (plateId === 'SEDAN_REAR' || plateId === 'SEDAN_TRUNK') {
    const open = plateId === 'SEDAN_TRUNK';
    return `<g data-prop="${open ? 'sedan-trunk' : 'sedan-rear'}" data-trunk="${open ? 'open' : 'closed'}" transform="translate(${x} ${y}) scale(${scale})"><ellipse cy="5" rx="205" ry="30" fill="#101716" opacity=".38"/><path d="M-184-28q-7-85 42-132l61-64q26-23 81-23t81 23l61 64q49 47 42 132l-32 53h-304Z" fill="#6f8784" stroke="#29383a" stroke-width="9"/><path d="M-125-164q24-47 48-66 27-21 77-21t77 21q24 19 48 66Z" fill="#abc2bc" stroke="#405354" stroke-width="7"/><path d="M-151-140h302l30 92h-362Z" fill="#66807c" stroke="#405354" stroke-width="6"/><path d="M-169-37h338v57h-338Z" fill="#394846" stroke="#29383a" stroke-width="8"/><path d="M-155-25h47v18h-47Zm263 0h47v18h-47Z" fill="#f2bf77"/><path d="M-120 19h240v20h-240Z" fill="#202a29"/>${open ? '<path d="M-145-40L-124-169Q0-193 124-169L145-40Z" fill="#4c625f" stroke="#29383a" stroke-width="8"/><path d="M-105-45L-92-142Q0-158 92-142L105-45Z" fill="#202b2a" stroke="#b09c77" stroke-width="5"/><path d="M-126-164L-122-184Q0-204 122-184L126-164" fill="none" stroke="#29383a" stroke-width="9"/>' : '<path d="M-142-110h284l27 72h-338Z" fill="#78908a" stroke="#405354" stroke-width="5"/>'}${[-141,141].map(cx=>`<circle cx="${cx}" cy="-20" r="25" fill="#202627"/>`).join('')}</g>`;
  }
  const door = plateId === 'SEDAN_DOOR';
  const progressOpen = door ? Math.max(0, Math.min(1, (progress - .18) / .48)) : 0;
  const angle = -64 * progressOpen;
  return `<g data-prop="sedan-side" transform="translate(${x} ${y}) scale(${scale})">${sedan(0, 0, 1, progress)}${door ? `<g data-door-state="${progressOpen <= 0 ? 'closed' : progressOpen >= 1 ? 'open' : 'intermediate'}" transform="translate(42 -108) rotate(${angle})"><path d="M-38-68h127l47 46v72H-45Z" fill="#607976" stroke="#29383a" stroke-width="7"/><path d="M-18-54h98l35 34H-18Z" fill="#a8c0ba" stroke="#405354" stroke-width="5"/><path d="M-25 25h92" stroke="#c8bea4" stroke-width="5"/></g>` : ''}</g>`;
}

function towTruck(x, y, scale = 1, progress = 0) {
  return `<g data-prop="tow-truck" data-center-x="${x}" transform="translate(${x} ${y}) scale(${scale})"><ellipse cy="10" rx="362" ry="34" fill="#111817" opacity=".4"/><path d="M-325-116H86V-42H-325Z" fill="#65716c" stroke="#252c2a" stroke-width="8"/><path d="M86-151h173q26 4 44 33l47 29v47H86Z" fill="#a6533e" stroke="#583027" stroke-width="8"/><path d="M117-134h130l42 42H117Z" fill="#a8c4c0" stroke="#60392e" stroke-width="5"/><path d="M-300-129H72l17-23h-389Z" fill="#869087" stroke="#37413c" stroke-width="5"/>${[-228,244].map((cx) => `<g transform="rotate(${(progress * 360).toFixed(1)} ${cx} -38)"><circle cx="${cx}" cy="-38" r="49" fill="#202627"/><circle cx="${cx}" cy="-38" r="25" fill="#aaa997"/><circle cx="${cx}" cy="-38" r="10" fill="#505a56"/><path d="M${cx - 19}-38h38m-19-19v38" stroke="#69716b" stroke-width="4"/></g>`).join('')}<path d="M327-80h25v20h-25Z" fill="#f0bd79"/></g>`;
}

function towWheelInsert(progress) {
  const distancePx = 560 * progress;
  const rotation = wheelAngleFromDistance(distancePx, 176).toFixed(1);
  const roadOffsetPx = distancePx === 0 ? 0 : -distancePx;
  const roadTexture = Array.from({ length: 9 }, (_, index) => {
    const x = -600 + index * 280;
    return `<path d="M${x} 181l104-4m36 3 78 5m-221 51q28-13 58 0m121-4 70 7" stroke="#b9b39e" stroke-width="7" opacity=".3"/>`;
  }).join('');
  return `<g data-prop="tow-wheel-insert" data-distance-px="${distancePx.toFixed(2)}" transform="translate(1030 842)"><g data-prop="road-texture" transform="translate(${roadOffsetPx.toFixed(2)} 0)">${roadTexture}</g><ellipse cx="-28" cy="32" rx="460" ry="36" fill="#111817" opacity=".38"/><path d="M-476-142H448v112H-476Z" fill="#66736c" stroke="#252c2a" stroke-width="12"/><path d="M-466-165H380" stroke="#a7a58f" stroke-width="8"/><g data-prop="tow-wheel" transform="rotate(${rotation} -180 -6)"><circle cx="-180" cy="-6" r="176" fill="#202627" stroke="#111716" stroke-width="17"/><circle cx="-180" cy="-6" r="105" fill="#a9a997" stroke="#4e5854" stroke-width="13"/><circle cx="-180" cy="-6" r="34" fill="#59645f" stroke="#303936" stroke-width="9"/><path d="M-180-105v198m-99-99h198m-169-70 140 140m0-140-140 140m-31-48 62 0m77 0 62 0m-93-93v62m0 77v62" stroke="#59645f" stroke-width="12"/></g><path d="M86-124h338v94H86Z" fill="#777f76" stroke="#343c37" stroke-width="10"/><path d="M-465-144v105m-410-105v105m430-105v105" stroke="#3b4540" stroke-width="13"/><path d="M-440-154h70" stroke="#c4ba9d" stroke-width="9"/></g>`;
}

function motorcycle(x, y, wheelDegrees = 0, riderShirt = null) {
  const rider = riderShirt ? `<g data-prop="motorcycle-rider" data-actor="DAMAR" transform="translate(4 -105) scale(.72)"><path d="M-42-25q-39 3-51 34l-18 72q-4 16 12 20 13 3 20-12l24-47 61-17Z" fill="#383d43" stroke="#292c2b" stroke-width="8" stroke-linejoin="round"/><path d="M42-25q39 3 51 34l18 72q4 16-12 20-13 3-20-12L55 42-6 25Z" fill="#383d43" stroke="#292c2b" stroke-width="8" stroke-linejoin="round"/><path d="M-44-135q45-28 89 0l20 95q-58 32-119 0Z" fill="${riderShirt}" stroke="#333735" stroke-width="9" stroke-linejoin="round"/><path d="M-35-122Q-65-136-95-112l-28 31m89-41q31-17 62 2l55 31" fill="none" stroke="#333735" stroke-width="24" stroke-linecap="round"/><path d="M-35-122Q-65-136-95-112l-28 31m89-41q31-17 62 2l55 31" fill="none" stroke="${riderShirt}" stroke-width="15" stroke-linecap="round"/><path d="M-124-81l-13 4m223-4 17 4" stroke="#a96f52" stroke-width="18" stroke-linecap="round"/><path d="M-35-184q0-63 44-68 50 3 52 55l-8 25q-37-17-81-2Z" fill="#25292b" stroke="#171b1c" stroke-width="8"/><path d="M54-194q29 6 30 27l-21 1" fill="#32383a" stroke="#171b1c" stroke-width="6"/><path d="M-35-184q13-16 35-17" fill="none" stroke="#737b79" stroke-width="5"/><path d="M39-185q21-5 30 8l-7 19-25 1Z" fill="#a96f52" stroke="#754b3b" stroke-width="4"/><circle cx="53" cy="-176" r="3.5" fill="#332b27"/><path d="M45-161q10 5 19 0" fill="none" stroke="#754b3b" stroke-width="3" stroke-linecap="round"/></g>` : '';
  return `<g data-prop="motorcycle" data-center-x="${x.toFixed(2)}" transform="translate(${x.toFixed(2)} ${y})"><ellipse cy="10" rx="196" ry="25" fill="#141a19" opacity=".4"/><circle cx="-112" cy="-18" r="49" fill="none" stroke="#292d2c" stroke-width="14"/><g transform="rotate(${wheelDegrees.toFixed(2)} -112 -18)" stroke="#9c9b8b" stroke-width="5"><path d="M-145-18h66m-33-33v66m-24-56 48 46m0-46-48 46" fill="none"/></g><circle cx="112" cy="-18" r="49" fill="none" stroke="#292d2c" stroke-width="14"/><g transform="rotate(${wheelDegrees.toFixed(2)} 112 -18)" stroke="#9c9b8b" stroke-width="5"><path d="M79-18h66m-33-33v66m-24-56 48 46m0-46-48 46" fill="none"/></g><path d="M-112-18l69-82h117l38 82h-224m69-82L3-18" fill="none" stroke="#5b6964" stroke-width="18" stroke-linejoin="round"/><path d="M-58-116H51l-22 27h-76Z" fill="#405154" stroke="#262f30" stroke-width="6"/><path d="M-43-120-1-151l52 30" fill="none" stroke="#9b7e5d" stroke-width="10"/>${rider}</g>`;
}

function warungPayment(shot, progress, frame) {
  const groupOrder = shot.id === 'SH014.02';
  const transfer = smoothstep((progress - .18) / .58);
  const buyerReach = smoothstep((progress - .04) / .48);
  const sellerReach = smoothstep((progress - .38) / .42);
  const cashX = 900 + 220 * transfer;
  const buyerX = 690 + 350 * buyerReach;
  const sellerX = 1330 - 240 * sellerReach;
  const owner = progress < .62 ? 'DAMAR' : 'JOKO';
  const billCount = groupOrder ? 3 : 1;
  const shirt = wardrobeAtFrame('DAMAR', frame).shirt;
  const bills = Array.from({ length: billCount }, (_, index) => `<g transform="translate(0 ${index * 8})"><rect x="-62" y="-22" width="124" height="44" rx="5" fill="#d1c29a" stroke="#5a4e3b" stroke-width="4"/><path d="M-49-12h98m-98 24h98" stroke="#8e805e" stroke-width="3" opacity=".7"/><circle r="9" fill="#9b8a63"/></g>`).join('');
  return `<g data-set="warung-payment-insert"><path d="M520 796Q960 770 1400 796l-30 48q-410 28-820 0Z" fill="#815638" stroke="#49372b" stroke-width="9"/><path d="M590 844v155m740-155v155" stroke="#49372b" stroke-width="20"/><g data-hand="DAMAR-payment" transform="translate(${buyerX.toFixed(2)} 728)"><path d="M-20 56q-8 40 36 49l74 8q32-2 28-25l-10-37Z" fill="${shirt}" stroke="#29383a" stroke-width="6"/><path d="M55 62q19-4 39 0l29 14q9 6 2 14-7 6-17 0l-26-9" fill="#a96f52" stroke="#754b3b" stroke-width="4"/></g><g data-hand="JOKO-receive" transform="translate(${sellerX.toFixed(2)} 728)"><path d="M20 56q8 40-36 49l-74 8q-32-2-28-25l10-37Z" fill="#80634f" stroke="#3e3027" stroke-width="6"/><path d="M-55 62q-19-4-39 0l-29 14q-9 6-2 14 7 6 17 0l26-9" fill="#a86c50" stroke="#704a38" stroke-width="4"/></g><g data-prop="payment-cash" data-bill-count="${billCount}" data-owner="${owner}" transform="translate(${cashX.toFixed(2)} 805)">${bills}</g>${!groupOrder ? '<g data-prop="single-coffee-cup" transform="translate(1170 800)"><path d="M-42-38h84l-7 57q-35 12-70 0Z" fill="#eee3c6" stroke="#796d58" stroke-width="5"/><path d="M-29-25h58l-4 31q-25 8-50 0Z" fill="#38271e"/><path d="M42-25q27-2 25 18-2 16-29 14" fill="none" stroke="#e7dbc1" stroke-width="8"/></g>' : ''}</g>`;
}

export function wheelAngleFromDistance(distancePx, radiusPx = 49) {
  return distancePx / radiusPx * 180 / Math.PI;
}

export function character(id, x, groundY, scale, frame, viseme, gesture = false, progress = 0, action = '', shotEndFrame = null, seated = false) {
  const p = actors[id] ?? actors.WARGA01;
  const wardrobe = wardrobeAtFrame(id, frame);
  const shirt = wardrobe.shirt;
  const shade = wardrobe.shade;
  const faceContours = {
    broad: 'M-75-520C-83-578-44-604 0-604S83-578 75-520L69-468C64-428 35-414 0-414S-64-428-69-468Z',
    oval: 'M-70-521C-73-581-39-606 0-606S73-581 70-521L63-470C58-430 31-417 0-417S-58-430-63-470Z',
    long: 'M-66-520C-70-586-37-612 0-612S70-586 66-520L60-464C55-421 30-405 0-405S-55-421-60-464Z',
    round: 'M-80-518C-85-572-49-601 0-601S85-572 80-518L72-465C66-425 36-413 0-413S-66-425-72-465Z',
    square: 'M-77-520C-81-578-45-603 0-603S81-578 77-520L75-466C73-429 43-414 0-414S-73-429-75-466Z',
    soft: 'M-69-521C-75-577-38-606 0-606S75-577 69-521L61-472C56-431 29-417 0-417S-56-431-61-472Z',
  };
  const faceContour = faceContours[p.faceShape] ?? faceContours.oval;
  const eyeGap = p.eyeGap ?? 27;
  const eyeShift = /look away|avoid eye contact/i.test(action) ? (id === 'RIAN' ? 8 : 0) : /watch Rian/i.test(action) ? -5 : 0;
  const bodyWidth = p.bodyWidth ?? 1;
  const hairMarkup = p.hijab ? '' : p.hairStyle === 'receding'
    ? `<path d="M-74-522q-2-67 74-70 65 0 74 54l-7 28q-24-28-49-28-38 0-61 34l-18 8Z" fill="${p.hair}" stroke="#332d2a" stroke-width="5"/><path d="M-73-513q-12 40-4 68m150-68q12 40 4 68" fill="none" stroke="#332d2a" stroke-width="12" stroke-linecap="round"/>`
    : p.hairStyle === 'shoulder'
      ? `<path d="M-75-522q-4-73 75-75 77 5 75 75l9 169q-17 16-37 7l-9-119q-4-31-38-31t-38 31l-9 119q-20 9-37-7Z" fill="${p.hair}" stroke="#332d2a" stroke-width="5"/><path d="M-70-412q8-52 28-70m84 70q-8-52-28-70" fill="none" stroke="#57423b" stroke-width="7" opacity=".7"/>`
      : p.hairStyle === 'neat'
        ? `<path d="M-73-521q-4-69 73-73 70 2 74 64l-9 24q-24-23-66-24-39 2-64 26Z" fill="${p.hair}" stroke="#332d2a" stroke-width="5"/><path d="M-56-563q25-19 57-17m11 0q22 1 38 13" fill="none" stroke="#51453c" stroke-width="5" opacity=".65"/>`
        : p.hairStyle === 'uneven-fringe'
          ? `<path d="M-70-520q-9-68 69-76 69 4 74 60l-11 35-19-17-11 18-23-28-17 20-14-16-24 24-20-10Z" fill="${p.hair}" stroke="#332d2a" stroke-width="5"/><path d="M-56-559q39-25 80-7" fill="none" stroke="#51413a" stroke-width="7"/>`
          : `<path d="M-75-518q3-73 75-75 63 2 76 57l-10 28q-36-23-66-22-35 0-64 25Z" fill="${p.hair}" stroke="#332d2a" stroke-width="5"/><path d="M42-535q21 14 24 39" fill="none" stroke="#51413a" stroke-width="8"/>`;
  const collarMarkup = p.collar === 'polo'
    ? `<path d="M-40-430l21 28 19-14 19 14 21-28" fill="${shirt}" stroke="${shade}" stroke-width="7" stroke-linejoin="round"/><path d="M0-402v48m-5-33h10m-10 20h10" stroke="#c6ad78" stroke-width="4"/>`
    : p.collar === 'button' || p.collar === 'work'
      ? `<path d="M-37-430l21 34 16-14 16 14 21-34" fill="${shirt}" stroke="${shade}" stroke-width="6" stroke-linejoin="round"/><path d="M0-395v74m-5-49h10m-10 21h10" stroke="#ddca9e" stroke-width="4" opacity=".8"/>`
      : p.collar === 'open'
        ? `<path d="M-38-430l22 37 16-13 17 13 21-37" fill="${shirt}" stroke="${shade}" stroke-width="6" stroke-linejoin="round"/><path d="M0-393v38" stroke="#d4c193" stroke-width="4" opacity=".7"/>`
        : `<path d="M-31-430q31 32 62 0" fill="none" stroke="${shade}" stroke-width="8"/>`;
  const authoredWalkFrame = eventFrame(action, /^walk\b/);
  const walking = authoredWalkFrame === null
    ? /walk|approach|carry|tracking|leaves|exit|arrive|moves/.test(action)
    : frame >= authoredWalkFrame;
  const phase = frame / 7 + x * .013;
  const gait = walking ? Math.sin(phase) * 16 : 0;
  const walkProgress = authoredWalkFrame !== null && shotEndFrame !== null
    ? eventProgress(frame, authoredWalkFrame, shotEndFrame - 1)
    : progress;
  const travel = walking && authoredWalkFrame === null ? (progress - .5) * 72 : 0;
  const carryRise = authoredWalkFrame !== null ? 72 * walkProgress : 0;
  const bob = Math.sin(frame / 15 + x * .01) * (walking ? 2.4 : gesture ? 1.4 : .7);
  const mouthMarkup = {
    REST: '<path d="M-17-445q17 5 34 0" fill="none" stroke="#74403a" stroke-width="3.5" stroke-linecap="round"/>',
    A: '<path d="M-17-445q17 27 34 0q-17 7-34 0Z" fill="#572928" stroke="#6e3432" stroke-width="3.5"/>',
    I: '<path d="M-18-445q18 11 36 0q-18 3-36 0Z" fill="#572928" stroke="#6e3432" stroke-width="3.5"/>',
    U: '<ellipse cx="0" cy="-444" rx="8" ry="12" fill="#572928" stroke="#6e3432" stroke-width="3.5"/>',
    O: '<ellipse cx="0" cy="-444" rx="14" ry="17" fill="#572928" stroke="#6e3432" stroke-width="3.5"/>',
    MBP: '<path d="M-18-445q18 2 36 0" fill="none" stroke="#6e3432" stroke-width="6" stroke-linecap="round"/>',
    FV: '<path d="M-17-445q17 12 34 0" fill="#572928" stroke="#6e3432" stroke-width="3.5"/><path d="M-9-444h18" stroke="#f0dfc8" stroke-width="3"/>',
    SZ: '<path d="M-16-444q16 7 32 0" fill="#572928" stroke="#6e3432" stroke-width="3.5"/><path d="M-9-444h18" stroke="#f0dfc8" stroke-width="2.5"/>',
  }[viseme] ?? '<path d="M-17-445q17 5 34 0" fill="none" stroke="#74403a" stroke-width="3.5" stroke-linecap="round"/>';
  const brow = /worry|hesitat|apolog|concern|awkward|avoid/.test(action) ? -5 : /smile|laugh|relieved/.test(action) ? 2 : 0;
  const armLeft = walking ? Math.sin(phase + Math.PI) * 12 : 0;
  const armRight = walking ? Math.sin(phase) * 12 : gesture ? -18 : 0;
  const belly = p.belly ? 10 : 0;
  const legsMarkup = seated
    ? `<path d="M-48-231H-7L-24-137q-5 30-32 48l-84 37q-21 8-28-8-6-15 13-25l74-49q18-13 20-40Z M7-231H48L61-176q4 27 24 40l74 48q18 12 9 26-9 14-27 5l-83-41q-29-16-35-47Z" fill="${p.pants}" stroke="#25292a" stroke-width="7" stroke-linejoin="round"/><path d="M-169-64q-15 4-18 15l-4 13h111q15-4 12-16l-12-13Zm169 11q1 15 16 17h111l-4-13q-4-13-20-15l-78-4Z" fill="#282a29"/>`
    : `<g transform="rotate(${gait.toFixed(1)} -27 -219)"><path d="M-47-229L-7-229L-10-129L-22-12Q-24-2-36-2H-53Q-62-8-56-25L-47-145Z" fill="${p.pants}" stroke="#25292a" stroke-width="5"/></g><g transform="rotate(${(-gait).toFixed(1)} 27 -219)"><path d="M7-229L47-229L56-145L62-25Q68-8 57-2H39Q27-2 25-12L10-129Z" fill="${p.pants}" stroke="#25292a" stroke-width="5"/></g><path d="M-47-13q-24 2-46 10-9 5-5 14h85l18-15 19 15h85q4-9-6-14-22-8-47-10l-23-18h-56Z" fill="#282a29"/>`;
  const rianMismatch = frame < 2640 || (frame >= 9120 && frame < 10920);
  const footwearMarkup = id === 'RIAN' && !seated
    ? `<g data-prop="footwear" data-actor="RIAN" data-style="${rianMismatch ? 'mismatched-sandals' : 'sandals'}"><path d="M-91 3q42-14 82 0l7 10h-86Z" fill="#9a7850" stroke="#34302a" stroke-width="5"/><path d="M2 3q42-14 82 0l7 10H9Z" fill="${rianMismatch ? '#687b7b' : '#9a7850'}" stroke="#34302a" stroke-width="5"/><path d="M-80 1l19-21h34l14 21m26 0 19-21h34l14 21" fill="none" stroke="#4c4235" stroke-width="9" stroke-linecap="round"/><path d="M-91 4q8-8 16 0m-10 6q8-8 16 0m71-6q8-8 16 0m-10 6q8-8 16 0" stroke="#b17a58" stroke-width="5" stroke-linecap="round"/></g>`
    : '';
  return `<g data-actor="${id}" data-pose="${seated ? 'seated' : 'standing'}" transform="translate(${(x + travel).toFixed(2)} ${(groundY + bob - carryRise).toFixed(2)}) scale(${scale})">
    <g transform="scale(${bodyWidth} 1)">
    <ellipse cy="-3" rx="120" ry="20" fill="#0d1110" opacity=".24"/>
    ${legsMarkup}
    ${footwearMarkup}
    ${p.shorts ? '<path d="M-48-226h98l-9 69H8L0-183l-9 26h-35Z" fill="#5b6465" stroke="#343b3d" stroke-width="4"/>' : ''}
    <g transform="rotate(${armLeft.toFixed(1)} -78 -402)"><path d="M-72-411q-38 12-42 54l12 78q4 17 18 12 12-4 13-18l-1-56 26-40Z" fill="${shade}" stroke="#443b35" stroke-width="4"/><path d="M-102-355q-8 31 5 63 4 15 18 9 10-4 7-16l-9-62Z" fill="${shirt}" stroke="#443b35" stroke-width="4"/><path d="M-84-287q-8 22-3 33 6 12 17 3l9-24Z" fill="${p.skin}" stroke="#754b3b" stroke-width="3"/></g>
    <g transform="rotate(${armRight.toFixed(1)} 78 -402)"><path d="M72-411q38 12 42 54l-12 78q-4 17-18 12-12-4-13-18l1-56-26-40Z" fill="${shade}" stroke="#443b35" stroke-width="4"/><path d="M102-355q8 31-5 63-4 15-18 9-10-4-7-16l9-62Z" fill="${shirt}" stroke="#443b35" stroke-width="4"/><path d="M84-287q8 22 3 33-6 12-17 3l-9-24Z" fill="${p.skin}" stroke="#754b3b" stroke-width="3"/></g>
    <path d="M-82-413q24-29 53-29h58q31 0 53 29l-11 176q-70 ${18 + belly} -142 0Z" fill="${shirt}" stroke="#3d3934" stroke-width="5"/>
    <path d="M-62-430l25 38 20-24 17 27 21-40" fill="none" stroke="${p.shade}" stroke-width="9" opacity=".72"/>
    ${p.apron ? '<path d="M-58-371q58 12 116 0l10 132h-136Z" fill="#51443a" stroke="#392f28" stroke-width="5"/><path d="M-36-282h72" stroke="#b99b73" stroke-width="5" opacity=".65"/>' : ''}
    ${p.watch ? '<g data-prop="wrist-watch" data-side="anatomical-left"><rect x="106" y="-318" width="17" height="31" rx="5" fill="#c6ad78"/><circle cx="114.5" cy="-303" r="6" fill="#263132"/></g>' : ''}
    ${collarMarkup}
    <path d="M-16-442v-40h32v40Z" fill="${p.skin}"/>
    <path d="${faceContour}" fill="${p.skin}" stroke="#784e3c" stroke-width="4"/>
    ${p.hijab ? '<path d="M-76-516q-3-70 76-75 79 7 76 75l31 206q-45 31-107 8-62 23-107-8Z" fill="#783e4d" stroke="#512d36" stroke-width="7"/><path d="M-62-457q4 54 62 68 58-14 62-68" fill="none" stroke="#a86570" stroke-width="5" opacity=".48"/><path d="M-68-491q12 8 23 0m90 0q11 8 23 0" stroke="#a67d67" stroke-width="3" opacity=".45"/>' : hairMarkup}
    <path d="M${-eyeGap - 15} ${-505 + brow}q15-12 30-2m${eyeGap * 2} 0q16-10 31 2" fill="none" stroke="#44322c" stroke-width="5" stroke-linecap="round"/>
    <path d="M${-eyeGap - 10}-493q10-9 20 0 0 11-10 11t-10-11Zm${eyeGap * 2}-0q10-9 20 0 0 11-10 11t-10-11Z" fill="#f1e7d4" stroke="#60483c" stroke-width="2"/>
    <ellipse cx="${-eyeGap + eyeShift}" cy="-492" rx="4.5" ry="5.5" fill="#332b27"/><ellipse cx="${eyeGap + eyeShift}" cy="-492" rx="4.5" ry="5.5" fill="#332b27"/><circle cx="${-eyeGap + eyeShift + 1}" cy="-494" r="1.5" fill="#fff2da"/><circle cx="${eyeGap + eyeShift + 1}" cy="-494" r="1.5" fill="#fff2da"/>
    <path d="M0-486l-5 26 11 2" fill="none" stroke="#8b6048" stroke-width="4" stroke-linecap="round"/>
    ${mouthMarkup}
    <path d="M-57-458q12 7 23 0m68 0q11 7 23 0" stroke="#ca8c6c" stroke-width="4" fill="none" opacity=".55"/>
    ${gesture ? /\bknocks?\b/i.test(action)
      ? `<g data-gesture="door-knock" transform="rotate(-18 118 -356) translate(0 ${(-Math.abs(Math.sin(frame / 2.7)) * 7).toFixed(2)})"><path d="M74-360q29-16 59 0l12 25q-13 22-40 14l-28-9Z" fill="${p.skin}" stroke="#754b3b" stroke-width="4"/><path d="M104-354q15-10 29 1l8 12q-3 10-14 7l-20-5Z" fill="${p.skin}" stroke="#754b3b" stroke-width="4"/></g>`
      : `<g transform="rotate(-22 92 -345)"><path d="M74-360q29-16 59 0l12 25q-13 22-40 14l-28-9Z" fill="${p.skin}" stroke="#754b3b" stroke-width="4"/><path d="M112-358l13-20m-4 28 23-13m-25 22 26-3m-40 13 20 7" stroke="${p.skin}" stroke-width="8" stroke-linecap="round"/></g>` : ''}
    <path d="M-38-225q38 14 76 0" fill="none" stroke="#fff0d2" stroke-width="3" opacity=".16"/>
    </g>
  </g>`;
}

// Story-day wardrobe follows the authored timeline. These unspecified colors are
// restrained palette variants and remain candidates for visual review.
export function wardrobeAtFrame(id, frame) {
  const base = actors[id] ?? actors.WARGA01;
  if (id !== 'DAMAR') return { shirt: base.shirt, shade: base.shade, day: 'base' };
  if (frame >= 2640 && frame < 3144) return { shirt: '#557b92', shade: '#3e5b6d', day: 'D-6' };
  if (frame >= 3144 && frame < 3336) return { shirt: '#c8b99a', shade: '#8a806f', day: 'D-5' };
  if (frame >= 3336 && frame < 5760) return { shirt: '#6b7071', shade: '#4a5052', day: 'D-4' };
  if (frame >= 5760 && frame < 7440) return { shirt: '#607b83', shade: '#465b62', day: 'D-3' };
  if (frame >= 10920 && frame < 12240) return { shirt: '#c8b99a', shade: '#8a806f', day: 'D+1' };
  if (frame >= 12240 && frame < 12960) return { shirt: '#354f65', shade: '#273a4a', day: 'D+2' };
  if (frame >= 7440 && frame < 9120) return { shirt: base.shirt, shade: base.shade, day: 'D-1/unresolved' };
  return { shirt: base.shirt, shade: base.shade, day: 'D0' };
}

function ledgerGraphic({ x, y, state, owner = 'RATIH', close = 0, contact = false, slide = 0, grip = 'ledger-close-grip' }) {
  const angle = 168 * smoothstep(close);
  const closing = smoothstep(close);
  const spineX = x;
  const spineY = y;
  const pages = `<path d="M${spineX - 142} ${spineY - 66}q70-20 142 8v126q-71-27-142-5Z" fill="#e5d8bd" stroke="#584739" stroke-width="7"/><path d="M${spineX + 142} ${spineY - 66}q-70-20-142 8v126q71-27 142-5Z" fill="#e5d8bd" stroke="#584739" stroke-width="7"/><path d="M${spineX - 116} ${spineY - 31}h82m-82 25h82m-82 25h82m98-50h-82m82 25h-82m82 25h-82" stroke="#938873" stroke-width="4" opacity=".8"/>`;
  const coverScale = Math.max(.05, 1 - closing * .95);
  const cover = `<g transform="translate(${spineX} ${spineY - 58}) scale(${coverScale.toFixed(3)} 1) translate(${-spineX} ${-(spineY - 58)})" opacity="${(1 - closing).toFixed(3)}"><path d="M${spineX} ${spineY - 58}l142-12v145l-142 18Z" fill="#a7805a" stroke="#493a2f" stroke-width="8"/><path d="M${spineX + 22} ${spineY - 35}l97-8v89l-97 9Z" fill="none" stroke="#d0b88b" stroke-width="4"/><path d="M${spineX + 35} ${spineY + 5}h70m-70 18h70" stroke="#d0b88b" stroke-width="3" opacity=".8"/></g><g data-state="closed-cover" opacity="${smoothstep((closing - .56) / .44).toFixed(3)}"><path d="M${spineX - 75} ${spineY - 63}h150v137h-150Z" fill="#a7805a" stroke="#493a2f" stroke-width="8"/><path d="M${spineX - 52} ${spineY - 41}h104v91h-104Z" fill="none" stroke="#d0b88b" stroke-width="4"/><path d="M${spineX - 36} ${spineY + 1}h72m-72 19h72" stroke="#d0b88b" stroke-width="3" opacity=".8"/></g>`;
  const hand = contact ? `<g data-contact="${grip}" data-owner="${owner}"><path d="M${spineX + 42} ${spineY - 36}Q${spineX + 92} ${spineY - 14} ${spineX + 151} ${spineY + 1}" fill="none" stroke="#443b35" stroke-width="29" stroke-linecap="round"/><path d="M${spineX + 42} ${spineY - 36}Q${spineX + 92} ${spineY - 14} ${spineX + 151} ${spineY + 1}" fill="none" stroke="${owner === 'RATIH' ? '#d7c7ac' : '#6b7071'}" stroke-width="21" stroke-linecap="round"/><path d="M${spineX + 165} ${spineY + 1}q-20-15-42-7l-22 19q-5 10 7 13l24-12 14 9" fill="#a96f52" stroke="#754b3b" stroke-width="5" stroke-linejoin="round"/><path d="M${spineX + 165} ${spineY + 1}l18 4" stroke="#a96f52" stroke-width="14" stroke-linecap="round"/></g>` : '';
  return `<g data-prop="ledger-book" data-state="${state}" data-supported="table" data-owner="${owner}" data-hinge-degrees="${angle.toFixed(2)}" transform="translate(${slide.toFixed(2)} 0)"><ellipse cx="${x}" cy="${y + 82}" rx="166" ry="17" fill="#2b251f" opacity=".22"/><g opacity="${(1 - closing).toFixed(3)}">${pages}</g>${cover}${hand}</g>`;
}

function diningTableSurface() {
  return `<g data-support="DINING_TABLE" data-prop-support="ledger-book"><path d="M0 748Q960 710 1920 748v332H0Z" fill="#795c43"/><path d="M0 748Q960 710 1920 748" fill="none" stroke="#c2a27d" stroke-width="18"/><path d="M0 1036H1920" stroke="#4e392a" stroke-width="28" opacity=".78"/></g>`;
}

function diningFurniture() {
  return `<g data-set="dining-family-seats" fill="#60432f" stroke="#3e3027" stroke-width="9">${[
    { actor: 'DAMAR', x: 700 }, { actor: 'RATIH', x: 1280 }, { actor: 'NISA', x: 1510 },
  ].map(({ actor, x }) => `<g data-seat-for="${actor}" transform="translate(${x} 0)"><path d="M-96 779v-120q0-26 24-26h144q24 0 24 26v120" fill="#896747"/><path d="M-83 802v170m166-170v170" fill="none" stroke-width="16"/><path d="M-105 775h210v24h-210Z" fill="#a48359"/></g>`).join('')}</g>`;
}

function diningTableForeground() {
  return `<g data-prop="family-dining-table" data-support="DINING_TABLE"><path d="M400 768Q960 734 1520 768l-38 64q-522 42-1044 0Z" fill="#795c43" stroke="#493b30" stroke-width="12"/><path d="M490 824v212m940-212v212" stroke="#4e392a" stroke-width="30"/><path d="M454 779q506-34 1012 0" fill="none" stroke="#c2a27d" stroke-width="8"/></g>`;
}

function propLayer(plateId, shot, progress, frame) {
  const staging = shot.visual_2d.staging.toLowerCase();
  const wheelPhase = /approach|decelerates|leaves|depart|roll|translates|follows? distance/.test(staging) ? progress : 0;
  const truckNeeded = plateId.includes('TOW') || plateId.includes('LOADED_TOW') || /truck approaches|truck decelerates|truck stops|mobil derek datang|towing approach/.test(staging);
  const sedanNeeded = plateId.includes('SEDAN') || /sedan|mobil damar/.test(staging);
  const motorNeeded = plateId.includes('MOTOR') || /motorcycle|motor datang|motor arrives/.test(staging);
  let out = '';
  if (truckNeeded) {
    const loadedDeparture = plateId.includes('LOADED') && shot.id === 'SH065.01';
    const x = plateId.includes('LOADED') ? 1120 + (loadedDeparture ? progress * 1450 : 0) : -370 + progress * 1500;
    const y = plateId === 'TOW_WHEEL' ? 795 : 890;
    if (plateId === 'TOW_WHEEL') out += towWheelInsert(progress);
    else {
      out += towTruck(x, y, .88, wheelPhase);
      if (plateId.includes('LOADED')) {
        const cargoX = x - 105;
        const cargoY = y - 137;
        out += `<g data-prop="tow-bed-sedan" data-deck-supported="true" data-center-x="${cargoX}" data-center-y="${cargoY}">${sedan(cargoX, cargoY, .49, wheelPhase)}<g data-prop="sedan-tie-downs" transform="translate(${cargoX} ${cargoY}) scale(.49)"><path d="M-315 7L-250-75Q-211-105-172-75L-112 7M315 7L250-75Q211-105 172-75L112 7" fill="none" stroke="#313735" stroke-width="16" stroke-linecap="round" stroke-linejoin="round"/><path d="M-315 7L-250-75Q-211-105-172-75L-112 7M315 7L250-75Q211-105 172-75L112 7" fill="none" stroke="#b79d67" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/><circle cx="-315" cy="7" r="7" fill="#d1bd85"/><circle cx="315" cy="7" r="7" fill="#d1bd85"/></g></g>`;
      }
    }
  }
  if (sedanNeeded && !truckNeeded) {
    const vehicleScale = plateId.includes('3Q') ? 1.05 : .83;
    if (['SEDAN_FRONT', 'SEDAN_REAR', 'SEDAN_TRUNK', 'SEDAN_DOOR'].includes(plateId)) {
      out += sedanDetail(plateId, 1040, 883, vehicleScale, progress);
    } else out += sedan(1040, 883, vehicleScale, wheelPhase);
  }
  if (motorNeeded) {
    let motorProgress = null;
    if (plateId === 'GANG_MOTOR' && /wheel rotation from distance/.test(staging)) motorProgress = progress;
    if (plateId === 'WARUNG_MOTOR' && /motor arrival|over approach/.test(staging)) {
      const stopFrame = eventFrame(staging, /^stop before cut\b/);
      motorProgress = stopFrame === null ? progress : eventProgress(frame, shot.start_frame, stopFrame);
    }
    if (['SH033.02', 'SH075.02'].includes(shot.id)) motorProgress = 1;
    const arrival = ['SH033.01', 'SH075.01'].includes(shot.id);
    const travelPx = motorProgress === null ? 0 : (arrival ? 1475 : 1265) * motorProgress;
    const departing = shot.id === 'SH032.02';
    const motorX = motorProgress === null ? 1025 : departing ? 1025 + travelPx : arrival ? -450 + travelPx : -240 + travelPx;
    const wheelDegrees = wheelAngleFromDistance(travelPx);
    const riderPresent = departing
      || (shot.id === 'SH033.01' && frame < 6072)
      || shot.id === 'SH075.01';
    const riderShirt = wardrobeAtFrame('DAMAR', frame).shirt;
    out += motorcycle(motorX, 900, wheelDegrees, riderPresent ? riderShirt : null);
    if (['SH033.01', 'SH033.02', 'SH075.02'].includes(shot.id)
        && (shot.id !== 'SH033.01' || frame >= 6072)) {
      out += `<ellipse data-prop="helmet-seat-shadow" cx="${(motorX - 5).toFixed(2)}" cy="780" rx="37" ry="8" fill="#111817" opacity=".28"/>${helmetGraphic(motorX - 5, 758, 'placed')}`;
    }
  }
  if (shot.id === 'SH032.01' && frame < 5814) {
    out += helmetGraphic(856, 789, 'held');
  }
  if (plateId.includes('COFFEE') || plateId.includes('GLASS')) {
    out += `<g transform="translate(1130 736)"><ellipse cy="76" rx="109" ry="22" fill="#392d24"/><path d="M-91 0h182l-12 76q-79 26-158 0Z" fill="#eee3c6" stroke="#796d58" stroke-width="8"/><path d="M-61 15H61l-10 40q-51 18-102 0Z" fill="#38271e"/><path d="M90 18q54-5 52 28-3 27-57 24" fill="none" stroke="#e7dbc1" stroke-width="14"/></g>`;
  }
  if (plateId === 'WARUNG_PAY') out += warungPayment(shot, progress, frame);

  if (plateId.includes('WATCH')) {
    out += `<g data-prop="left-wrist-watch-insert" data-owner="DAMAR" transform="translate(1000 635)"><path d="M-146-30q146-72 292-30v65q-146 72-292 30Z" fill="#ad7655"/><path d="M-45-79h90l24 155h-138Z" fill="#80603d"/><circle r="48" fill="#242c2b" stroke="#d0b984" stroke-width="10"/><circle r="34" fill="#e1d6b8"/><path d="M0 0v-22m0 22 22 12" stroke="#333a37" stroke-width="5"/></g>`;
  }
  if (shot.id === 'SH028.01') {
    const slide = 240 * eventProgress(frame, 5040, 5064);
    const contact = frame >= 5034 && frame < 5076;
    const state = frame < 5040 ? 'resting' : frame < 5064 ? 'sliding' : 'settled';
    out += diningTableSurface() + `<g transform="rotate(-5 1074 712)">${ledgerGraphic({ x: 1074, y: 712, state, contact, slide, grip: 'ledger-slide-grip' })}</g>`;
  } else if (shot.id === 'SH031.01') {
    const close = frame < 5664 ? (frame - 5544) / 120 : 1;
    const contact = frame >= 5544 && frame < 5664;
    const state = frame < 5544 ? 'open' : frame < 5664 ? 'closing' : 'closed';
    out += diningTableSurface() + ledgerGraphic({ x: 1125, y: 812, state, owner: 'DAMAR', close, contact });
  } else if (plateId.includes('IURAN') || plateId.includes('LEDGER')) {
    out += `<g data-prop="ledger-book" data-state="resting" data-supported="table" data-owner="RATIH" transform="translate(1074 712) rotate(-5)"><path d="M-174-105h348l18 207h-348Z" fill="#a7805a" stroke="#493a2f" stroke-width="9"/><path d="M-147-79h292v162h-292Z" fill="#e3d4b5"/><path d="M-112-38h230m-230 39h230m-230 38h164" stroke="#7d735e" stroke-width="5"/><path d="M-131-88v176" stroke="#b9453d" stroke-width="7"/></g>`;
  }
  if (plateId === 'PHONE_BANK_INSERT') {
    const confirmed = frame >= 3708;
    const success = frame >= 3732;
    const state = success ? 'success' : confirmed ? 'processing' : 'ready';
    const button = success ? 'Berhasil' : confirmed ? 'Memproses' : 'Konfirmasi';
    const buttonFill = success ? '#477451' : confirmed ? '#8a7449' : '#596f85';
    out += `<g data-prop="bank-phone" data-screen-state="${state}" transform="translate(1110 714) rotate(-2)"><rect x="-84" y="-132" width="168" height="264" rx="21" fill="#202728" stroke="#d2c3a1" stroke-width="7"/><rect x="-73" y="-120" width="146" height="238" rx="12" fill="#e9e4d5"/><path d="M-24-111h48" stroke="#323b3b" stroke-width="5" stroke-linecap="round"/><circle cx="0" cy="105" r="6" fill="#a99b7e"/><text x="0" y="-86" text-anchor="middle" font-family="Arial,sans-serif" font-size="12" font-weight="700" letter-spacing="1.2" fill="#344245">TRANSFER</text><path d="M-50-68h100" stroke="#b8b2a4" stroke-width="2"/><text x="0" y="-43" text-anchor="middle" font-family="Arial,sans-serif" font-size="12" fill="#596361">Jumlah</text><text x="0" y="-15" text-anchor="middle" font-family="Arial,sans-serif" font-size="19" font-weight="700" fill="#263536">Rp750.000</text><rect x="-58" y="49" width="116" height="34" rx="7" fill="${buttonFill}"/><text x="0" y="71" text-anchor="middle" font-family="Arial,sans-serif" font-size="12" font-weight="700" fill="#fff8e9">${button}</text>${success ? '<circle cx="50" cy="-86" r="11" fill="#477451"/><path d="M44-86l5 5 8-10" fill="none" stroke="#fff8e9" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>' : ''}</g>`;
  } else if (plateId === 'PHONE_GROUP') {
    const correction = frame >= 8784;
    const sent = frame >= 8856;
    const rumorVisible = frame >= 8664;
    const state = correction ? sent ? 'correction-sent' : 'correction-draft' : rumorVisible ? 'rumor-visible' : 'group-open';
    const body = correction
      ? `<g data-message="rian-correction"><rect x="-67" y="-32" width="134" height="62" rx="10" fill="${sent ? '#c8dfc0' : '#f4efe2'}"/><text x="-58" y="-8" font-family="Arial,sans-serif" font-size="10" fill="#293732">Saya cuma lihat</text><text x="-58" y="8" font-family="Arial,sans-serif" font-size="10" fill="#293732">orang motret.</text>${sent ? '<path d="M47 18l5 5 9-11" fill="none" stroke="#477451" stroke-width="3" stroke-linecap="round"/>' : '<rect x="-67" y="42" width="134" height="30" rx="7" fill="#dce5dc"/><text x="0" y="62" text-anchor="middle" font-family="Arial,sans-serif" font-size="10" fill="#37453d">Kirim</text>'}</g>`
      : rumorVisible
        ? `<g data-message="warga04-rumor"><rect x="-67" y="-34" width="134" height="61" rx="10" fill="#f4efe2"/><text x="-58" y="-10" font-family="Arial,sans-serif" font-size="9.5" fill="#293732">Serius? Pak Damar</text><text x="-58" y="7" font-family="Arial,sans-serif" font-size="9.5" fill="#293732">bangkrut?</text></g>`
        : '<rect x="-67" y="-22" width="104" height="30" rx="10" fill="#f4efe2" opacity=".75"/>';
    out += `<g data-prop="group-phone" data-screen-state="${state}" transform="translate(1110 714) rotate(-4)"><rect x="-84" y="-132" width="168" height="264" rx="21" fill="#202728" stroke="#c8b99c" stroke-width="7"/><rect x="-73" y="-120" width="146" height="238" rx="12" fill="#e4e9e2"/><path d="M-24-111h48" stroke="#323b3b" stroke-width="5" stroke-linecap="round"/><circle cx="0" cy="105" r="6" fill="#a99b7e"/><path d="M-70-88h140v34H-70Z" fill="#6d8579"/><text x="0" y="-66" text-anchor="middle" font-family="Arial,sans-serif" font-size="11" font-weight="700" fill="#fff8e9">Grup warga</text>${body}</g>`;
  } else if (plateId.includes('PHONE') && !plateId.includes('PHONE_TUITION')) {
    out += `<g transform="translate(1110 714) rotate(-6)"><rect x="-60" y="-105" width="120" height="212" rx="18" fill="#202728" stroke="#c0b498" stroke-width="6"/><rect x="-49" y="-87" width="98" height="164" rx="7" fill="#718d88"/><path d="M-31-56h63m-63 23h63m-63 23h43m-43 40h58" stroke="#e6deca" stroke-width="7" opacity=".8"/><circle cy="89" r="7" fill="#c3b391"/></g>`;
  }
  if (plateId.includes('KEY')) {
    const receiverGrip = eventFrame(staging, /^grip\b/);
    const release = eventFrame(staging, /^release\b/);
    const handoff = eventProgress(frame, receiverGrip, release);
    const x = 1090 + 32 * handoff;
    out += `<g data-prop="key" transform="translate(${x.toFixed(2)} 714) rotate(-18)"><circle cx="-46" r="37" fill="none" stroke="#d4bf87" stroke-width="14"/><path d="M-8 0h146v22h-24v21h-21V22H72v21H50V22H-8Z" fill="#c5ae77" stroke="#776444" stroke-width="5"/></g>`;
  }
  if (plateId === 'GATE' || /sliding gate/.test(staging)) {
    const slide = smoothstep(progress) * 238;
    out += `<g transform="translate(${-206 + slide} 0)"><rect x="204" y="430" width="516" height="217" fill="#706852" stroke="#383b35" stroke-width="14"/><path d="M235 447v184m54-184v184m54-184v184m54-184v184m54-184v184m54-184v184m54-184v184m54-184v184m54-184v184" stroke="#403f36" stroke-width="10"/><path d="M204 480h516m-516 112h516" stroke="#b4a47f" stroke-width="8" opacity=".7"/></g>`;
  }
  if (/ladder/.test(staging) || plateId.includes('LADDER')) {
    out += `<g transform="translate(1170 822) rotate(-12)"><path d="M-46 0L-18-366m88 366L42-366" stroke="#9a7953" stroke-width="15" stroke-linecap="round"/>${Array.from({ length: 8 }, (_, i) => `<path d="M${-28 + i * 1.5} ${-38 - i * 42}H${56 - i * 1.5}" stroke="#d0ad7b" stroke-width="11" stroke-linecap="round"/>`).join('')}</g>`;
  }
  if (/suitcase|luggage/.test(staging)) {
    const liftStart = eventFrame(staging, /^lift\b/);
    const clearLip = eventFrame(staging, /^clear lip\b/);
    const lift = 34 * eventProgress(frame, liftStart, clearLip);
    out += `<g data-prop="suitcase" transform="translate(1100 ${865 - lift})"><rect x="-104" y="-130" width="208" height="128" rx="15" fill="#71665a" stroke="#322f2b" stroke-width="9"/><path d="M-42-130v-34q42-35 84 0v34m-146 8v100m208-100v100" fill="none" stroke="#b7a783" stroke-width="11"/><path d="M-76-103v74m152-74v74" stroke="#3f3e38" stroke-width="5" opacity=".65"/></g>`;
  }
  if (plateId.includes('EVENT_TABLE') || /shared table|table carry|table placement/.test(staging)) {
    const liftStart = eventFrame(staging, /^lift\b/);
    const heightFrame = eventFrame(staging, /^height\b/);
    const walkFrame = eventFrame(staging, /^walk\b/);
    const lift = 26 * eventProgress(frame, liftStart, heightFrame);
    const carry = walkFrame === null ? 0 : 72 * eventProgress(frame, walkFrame, shot.end_frame - 1);
    out += `<g data-prop="event-table" transform="translate(1020 ${850 - lift - carry})"><path d="M-360-26Q0-45 360-22L343 24Q0 40-343 24Z" fill="#98744e" stroke="#4d3e30" stroke-width="8"/><path d="M-303 26l-14 155m620-155 14 155" stroke="#513f2d" stroke-width="22" stroke-linecap="round"/><path d="M-310-10h620" stroke="#c8aa78" stroke-width="6" opacity=".7"/></g>`;
  }
  if (plateId === 'EVENT_CHAIRS') {
    const placement = shot.id === 'SH072.02';
    const lowering = placement ? smoothstep(progress) : 0;
    const chairBob = placement ? 0 : Math.sin(frame / 5) * 4;
    const chairSpecs = [
      { actor: 'WARGA01', x: 674, phase: 0 },
      { actor: 'WARGA02', x: 934, phase: Math.PI },
    ];
    out += `<g data-set="resident-chair-handling">${chairSpecs.map(({ actor, x, phase }) => {
      const placementDrop = lowering * 104;
      const top = 642 + placementDrop + chairBob;
      const foot = 886 + placementDrop + chairBob;
      const state = placement && lowering >= 0.98 ? 'grounded' : placement ? 'lowering' : 'carried';
      return `<g data-prop="resident-chair" data-carrier="${actor}" data-state="${state}" data-foot-y="${foot.toFixed(1)}" transform="translate(${x} ${top.toFixed(1)})"><ellipse cx="0" cy="${(990 - top + 4).toFixed(1)}" rx="62" ry="10" fill="#111817" opacity=".19"/><path d="M-44 0V244M44 0V244M-36 110L-44 244M36 110L44 244" fill="none" stroke="#493b2d" stroke-width="13" stroke-linecap="round"/><path d="M-48 0h96v20h-96Z" fill="#876a49" stroke="#44372b" stroke-width="6"/><path d="M-49 93q49-13 98 0v22q-49 14-98 0Z" fill="#a48359" stroke="#493b2d" stroke-width="7"/><path d="M-47 103h94" stroke="#d0b184" stroke-width="5" opacity=".65"/></g>`;
    }).join('')}</g>`;
  }
  if (plateId.includes('PHONE_TUITION')) {
    out += `<g data-prop="tuition-phone" data-screen-state="paid" transform="translate(1120 715) rotate(-4)"><rect x="-82" y="-108" width="164" height="216" rx="17" fill="#202728" stroke="#c9ba98" stroke-width="7"/><rect x="-68" y="-91" width="136" height="173" rx="6" fill="#e8e2ce"/><path d="M-48-59h95" stroke="#9aa397" stroke-width="2"/><text x="0" y="-35" text-anchor="middle" font-family="Arial,sans-serif" font-size="12" fill="#58635a">Pendaftaran</text><text x="0" y="-5" text-anchor="middle" font-family="Arial,sans-serif" font-size="20" font-weight="700" fill="#365d43">LUNAS</text><circle cy="36" r="28" fill="#487458"/><path d="M-13 36l9 10 19-22" fill="none" stroke="#fff8e9" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/><circle cy="96" r="5" fill="#d5c8a8"/></g>`;
  }
  return out;
}

function foreground(family, progress, shotId = '') {
  const drift = (progress - .5) * 32;
  if (family === 'gang' || family === 'neighborhood') {
    const gate = shotId === 'SH003.02' ? '' : ['SH032.01', 'SH032.02'].includes(shotId) ? openCarportGate() : fence();
    return `<g transform="translate(${drift} 0)">${gate}<path d="M0 770 Q220 742 470 770T950 772T1430 768T1920 770" fill="none" stroke="#ddcdaa" stroke-width="8" opacity=".42"/><path d="M30 958q50-24 100-4m1620-28q90-30 170 2" fill="none" stroke="#51614e" stroke-width="20"/></g>`;
  }
  if (family === 'warung') return `<g opacity=".76"><path d="M0 962H1920" stroke="#d4be94" stroke-width="8"/><path d="M65 967v-182m1710 182V783" stroke="#40352d" stroke-width="18"/></g>`;
  return '<path d="M0 1030H1920" stroke="#4f493e" stroke-width="16" opacity=".45"/>';
}

function cameraTransform(shot, progress, depth, framingScale = 1) {
  const movement = (shot.visual_2d.camera || shot.movement).toLowerCase();
  const track = movement.includes('track') ? (smoothstep(progress) - .5) * -38 * depth : 0;
  const push = movement.includes('push') ? 1 + smoothstep(progress) * .055 * depth : movement.includes('pullback') ? 1.04 - smoothstep(progress) * .04 * depth : 1;
  const scale = push * framingScale;
  return `translate(${track.toFixed(2)} 0) translate(960 540) scale(${scale.toFixed(4)}) translate(-960 -540)`;
}

function eventTableGrip(frame, staging, progress) {
  const gripFrame = eventFrame(staging, /grips?/i);
  const liftFrame = eventFrame(staging, /lift/i);
  const walkFrame = eventFrame(staging, /walk/i);
  if (gripFrame === null || frame < gripFrame) return '';
  const amount = eventProgress(frame, gripFrame - 12, gripFrame);
  const lift = liftFrame === null ? 0 : 26 * eventProgress(frame, liftFrame, eventFrame(staging, /height/i));
  const carry = walkFrame === null ? 0 : 72 * eventProgress(frame, walkFrame, 12107);
  const top = 850 - lift - carry;
  const hands = [
    { actor: 'DAMAR', shoulder: 0, handX: 700, depth: -5 },
    { actor: 'DAMAR', shoulder: 1, handX: 724, depth: 27 },
    { actor: 'RIAN', shoulder: 0, handX: 1316, depth: -5 },
    { actor: 'RIAN', shoulder: 1, handX: 1340, depth: 27 },
  ];
  return `<g data-contact="event-table-four-grip" opacity="${amount.toFixed(3)}">${hands.map(({ actor, shoulder, handX, depth }) => {
    const x = actor === 'DAMAR' ? 520 : 1520;
    const side = shoulder === 0 ? -1 : 1;
    const startX = x + side * 62 * 0.78;
    const startY = 990 - 397 * 0.78;
    const elbowX = startX + (handX - startX) * 0.55;
    const elbowY = 990 - 250 * 0.78;
    const sleeve = actor === 'DAMAR' ? '#a09176' : '#46634c';
    const skin = actor === 'DAMAR' ? '#a96f52' : '#ad7454';
    return `<g data-hand="${actor}-${shoulder === 0 ? 'left' : 'right'}" data-grip-end="${actor === 'DAMAR' ? 'left' : 'right'}" data-grip-x="${handX}"><path d="M${startX} ${startY} Q${elbowX} ${elbowY - 18} ${handX} ${top + depth}" fill="none" stroke="#443b35" stroke-width="40" stroke-linecap="round"/><path d="M${startX} ${startY} Q${elbowX} ${elbowY - 18} ${handX} ${top + depth}" fill="none" stroke="${sleeve}" stroke-width="31" stroke-linecap="round"/><ellipse cx="${handX}" cy="${top + depth}" rx="17" ry="12" fill="${skin}" stroke="#754b3b" stroke-width="4"/></g>`;
  }).join('')}</g>`;
}

export function resolveFrame(frame) {
  if (!Number.isInteger(frame) || frame < 0 || frame >= timeline.frame_count) throw new RangeError(`Frame must be an integer in [0, ${timeline.frame_count})`);
  const shot = findContaining(timeline.subshots, frame);
  if (!shot) throw new Error(`No subshot contains frame ${frame}`);
  const replacement = scene01Cue(frame);
  const cue = replacement === undefined ? findContaining(cuesByStart, frame) : replacement;
  const speechCue = replacement === undefined && cue?.speaker ? speechBySlotStart.get(cue.start_sample) ?? null : null;
  const plate = plateById.get(shot.visual_2d.plate);
  if (!plate) throw new Error(`Missing plate ${shot.visual_2d.plate} for ${shot.id}`);
  return { frame, shot, cue, speechCue, plate, progress: (frame - shot.start_frame) / Math.max(1, shot.end_frame - shot.start_frame - 1) };
}

export function renderFrameSvg(frame) {
  const state = resolveFrame(frame);
  const { shot, cue, speechCue, plate, progress } = state;
  const family = plate.family;
  const framing = shot.visual_2d.framing;
  const framingScale = framing === 'close' ? 1.35 : framing === 'insert' ? 1.62 : framing === 'medium' ? 1.08 : 1;
  const scene = neighborhood(family, frame, shot.visual_2d.backdrop_override ?? plate.id);
  const cast = actorForPlate(shot, plate, cue);
  const baseScale = framing === 'wide' ? .78 : framing === 'medium' ? .91 : 1.12;
  const mouthSpeaker = cue?.speaker?.toUpperCase().replaceAll(' ', '');
  const viseme = visemeAtFrame(frame, speechCue);
  const groupTable = shot.id === 'SH014.01'
    ? `<g data-prop="four-coffee-orders"><path d="M170 780Q960 752 1750 780L1685 824Q960 799 235 824Z" fill="#92613e" stroke="#493629" stroke-width="12"/><path d="M235 818v152m1450-152v152" stroke="#4a382b" stroke-width="30"/><path d="M300 843h1280v30H300Z" fill="#6e4932"/>${[390,760,1160,1510].map((x, i) => `<g data-order="${i + 1}" transform="translate(${x} 704)"><ellipse cy="75" rx="54" ry="11" fill="#2b241e" opacity=".24"/><path d="M-43 0h86l-7 67q-36 13-72 0Z" fill="#eee3c6" stroke="#796d58" stroke-width="6"/><path d="M-29 16h58l-5 36q-24 9-48 0Z" fill="#38271e"/><path d="M43 17q27-2 25 18-2 16-29 15" fill="none" stroke="#e7dbc1" stroke-width="9"/><path d="M-47-5h94" stroke="#f8eedb" stroke-width="7" stroke-linecap="round"/></g>`).join('')}</g>`
    : '';
  const actorSvg = cast.map((id, index) => {
    const damarRiding = id === 'DAMAR' && (
      shot.id === 'SH032.02'
      || (shot.id === 'SH033.01' && frame < 6072)
      || shot.id === 'SH075.01'
    );
    if (damarRiding) return '';
    const vehicleInspected = ['SEDAN_FRONT','SEDAN_REAR','SEDAN_DOOR'].includes(plate.id) && ['INSPECTOR','DAMAR'].includes(id);
    const x = Number.isFinite(shot.visual_2d.position_override?.[id])
      ? shot.visual_2d.position_override[id]
      : shot.id === 'SH026.01' && id === 'NISA'
      ? 1486 + 318 * smoothstep(progress)
      : ['SH033.01', 'SH033.02', 'SH075.01', 'SH075.02'].includes(shot.id)
      ? id === 'DAMAR' ? 1370 : 600
      : shot.id === 'SH073.01'
      ? id === 'DAMAR' ? 520 : 1520
      : vehicleInspected ? 1470 : actorPosition(id, family, framing, index, cast.length);
    const seated = shot.id === 'SH014.01' || (family === 'dining' && !(shot.id === 'SH026.01' && id === 'NISA'));
    const ground = seated ? 972 : family === 'dining' ? 950 : family === 'warung' ? 945 : 990;
    const action = shot.id === 'SH026.01' && id !== 'NISA'
      ? ''
      : shot.id === 'SH004.01' && id === 'RIAN'
        ? `${shot.visual_2d.staging.toLowerCase()} look away and avoid eye contact`
        : shot.id === 'SH004.01' && id === 'RT'
          ? `${shot.visual_2d.staging.toLowerCase()} watch Rian`
          : shot.visual_2d.staging.toLowerCase();
    const gesture = gestureForActor(action, id, cast.length, frame);
    const actor = character(id, x, ground, baseScale, frame, mouthSpeaker === id ? viseme : 'REST', gesture, progress, action, shot.end_frame, seated);
    if (id === 'DAMAR' && shot.id === 'SH032.01' && frame >= 5814) {
      const donning = smoothstep((frame - 5814) / 34);
      const helmetX = 856 + (760 - 856) * donning;
      const helmetY = 789 - 500 * Math.sin(donning * Math.PI / 2) + 290 * donning;
      const release = smoothstep((donning - .82) / .18);
      const handX = helmetX - 24 + (840 - (helmetX - 24)) * release;
      const handY = helmetY + 10 + (795 - (helmetY + 10)) * release;
      const elbowX = (820 + handX) / 2 + 24;
      const elbowY = (676 + handY) / 2 + 24;
      const sleeve = wardrobeAtFrame('DAMAR', frame).shirt;
      const armOpacity = 1 - release;
      const gripArm = armOpacity <= 0 ? '' : `<g data-contact="helmet-grip" data-owner="DAMAR" opacity="${armOpacity.toFixed(3)}"><path d="M820 676Q${elbowX.toFixed(2)} ${elbowY.toFixed(2)} ${handX.toFixed(2)} ${handY.toFixed(2)}" fill="none" stroke="#443b35" stroke-width="28" stroke-linecap="round"/><path d="M820 676Q${elbowX.toFixed(2)} ${elbowY.toFixed(2)} ${handX.toFixed(2)} ${handY.toFixed(2)}" fill="none" stroke="${sleeve}" stroke-width="19" stroke-linecap="round"/></g>`;
      const grippingHand = armOpacity <= 0 ? '' : `<ellipse data-hand="DAMAR-helmet" cx="${handX.toFixed(2)}" cy="${handY.toFixed(2)}" rx="10" ry="8" fill="#a96f52" stroke="#754b3b" stroke-width="3" opacity="${armOpacity.toFixed(3)}"/>`;
      return actor + gripArm + helmetGraphic(helmetX, helmetY, donning >= .98 ? 'worn' : 'donning', 'DAMAR', 1 + .45 * donning) + grippingHand;
    }
    return actor;
  }).join('') + (['SH041.01','SH041.02'].includes(shot.id) ? '<g data-set="inspector-photograph-pose"><path d="M1400 621Q1416 651 1424 692M1540 621Q1524 651 1516 692" fill="none" stroke="#454b4c" stroke-width="38" stroke-linecap="round"/><path d="M1400 621Q1416 651 1424 692M1540 621Q1524 651 1516 692" fill="none" stroke="#777c80" stroke-width="28" stroke-linecap="round"/><ellipse cx="1420" cy="691" rx="15" ry="11" fill="#ac7659" stroke="#754b3b" stroke-width="3"/><ellipse cx="1520" cy="691" rx="15" ry="11" fill="#ac7659" stroke="#754b3b" stroke-width="3"/><g data-prop="inspection-camera" transform="translate(1470 680)"><path d="M-49-23h27l10-15h33l9 15h20q10 0 10 10v42q0 10-10 10h-99q-10 0-10-10v-42q0-10 10-10Z" fill="#252c2d" stroke="#b9ac8c" stroke-width="5"/><circle cx="0" cy="8" r="20" fill="#101819" stroke="#81918b" stroke-width="5"/><circle cx="0" cy="8" r="9" fill="#607c7c"/><circle cx="52" cy="-13" r="4" fill="#d1c091"/></g></g>' : '') + (shot.id.startsWith('SH072.') ? `<g data-set="resident-chair-grips">${cast.map((actor) => { const x = actorPosition(actor, family, framing, cast.indexOf(actor), cast.length); const drop = shot.id === 'SH072.02' ? 104 * smoothstep(progress) : 0; const handY = 742 + drop; const sleeve = actor === 'WARGA01' ? '#a09176' : '#46634c'; const skin = actor === 'WARGA01' ? '#ad7454' : '#a96f52'; return `<g data-contact="chair-grip" data-actor="${actor}"><path d="M${(x + 61).toFixed(1)} 694Q${(x + 88).toFixed(1)} 723 ${(x + 70).toFixed(1)} ${handY.toFixed(1)}" fill="none" stroke="#443b35" stroke-width="27" stroke-linecap="round"/><path d="M${(x + 61).toFixed(1)} 694Q${(x + 88).toFixed(1)} 723 ${(x + 70).toFixed(1)} ${handY.toFixed(1)}" fill="none" stroke="${sleeve}" stroke-width="20" stroke-linecap="round"/><ellipse cx="${(x + 70).toFixed(1)}" cy="${handY.toFixed(1)}" rx="12" ry="10" fill="${skin}" stroke="#754b3b" stroke-width="3"/></g>`; }).join('')}</g>` : '');
  const seats = shot.id === 'SH014.01'
    ? `<g data-set="four-seated-places" fill="#60432f" stroke="#3e3027" stroke-width="9">${[430,780,1130,1480].map((x) => `<g transform="translate(${x} 0)"><path d="M-96 765v-93q0-24 23-24h146q23 0 23 24v93" fill="#896747"/><path d="M-84 794v170m168-170v170" fill="none" stroke-width="16"/></g>`).join('')}</g>`
    : family === 'dining' ? diningFurniture() : '';
  const props = propLayer(plate.id, shot, progress, frame) + (family === 'event' ? eventFurniture() : '');
  const tableForeground = family === 'dining' && !['SH028.01', 'SH031.01'].includes(shot.id) ? diningTableForeground() : '';
  const fade = shot.id === 'SH081.01' ? smoothstep((frame - 12936) / 23) : 0;
  const suffix = shot.id.replaceAll('.', '-');
  const skyTransform = cameraTransform(shot, progress, .16, framingScale);
  const distantTransform = cameraTransform(shot, progress, .32, framingScale);
  const buildingTransform = cameraTransform(shot, progress, .52, framingScale);
  const groundTransform = cameraTransform(shot, progress, .78, framingScale);
  const contactTransform = cameraTransform(shot, progress, .78, framingScale);
  const foregroundTransform = cameraTransform(shot, progress, 1, framingScale);
  return `<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="${WIDTH}" height="${HEIGHT}" viewBox="0 0 ${WIDTH} ${HEIGHT}" role="img" aria-label="${esc(shot.id)} frame ${frame}">
  <title>ACAKADUL EP001 ${esc(shot.id)} frame ${frame}</title>
  <defs>
    <linearGradient id="grade-${suffix}" x2="0" y2="1"><stop stop-color="#ffe5ba" stop-opacity=".12"/><stop offset=".58" stop-color="#172126" stop-opacity="0"/><stop offset="1" stop-color="#11191b" stop-opacity=".3"/></linearGradient>
    <radialGradient id="vignette-${suffix}"><stop offset=".54" stop-color="#0d1517" stop-opacity="0"/><stop offset="1" stop-color="#0d1517" stop-opacity=".38"/></radialGradient>
    <filter id="shadow-${suffix}" x="-30%" y="-100%" width="160%" height="300%"><feGaussianBlur stdDeviation="7"/></filter>
  </defs>
  <g data-camera="authored-planar">
    <g data-depth="sky" transform="${skyTransform}">${scene.sky}</g>
    <g data-depth="distant" transform="${distantTransform}">${scene.distant}</g>
    <g data-depth="buildings" transform="${buildingTransform}">${scene.buildings}${scene.setPieces}</g>
    <g data-depth="ground" transform="${groundTransform}">${scene.ground}</g>
    <g data-depth="props" transform="${contactTransform}">${props}${seats}</g>
    <g data-depth="actors" transform="${contactTransform}">${actorSvg}${shot.id === 'SH073.01' ? eventTableGrip(frame, shot.visual_2d.staging, progress) : ''}</g>
    <g data-depth="table-foreground" transform="${contactTransform}">${groupTable}${tableForeground}</g>
    <g data-depth="foreground" transform="${foregroundTransform}">${shot.visual_2d.foreground_override === 'clear' ? '' : foreground(family, progress, shot.id)}</g>
    <rect width="${WIDTH}" height="${HEIGHT}" fill="url(#grade-${suffix})" pointer-events="none"/>
    <rect width="${WIDTH}" height="${HEIGHT}" fill="url(#vignette-${suffix})" pointer-events="none"/>
    ${fade > 0 ? `<rect width="${WIDTH}" height="${HEIGHT}" fill="#000" opacity="${fade.toFixed(4)}"/>` : ''}
  </g>
</svg>`;
}

export { timeline };
