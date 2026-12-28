import timeline from '../audio/alignment/CUE_TIMELINE_DRAFT.json' with { type: 'json' };

export const WIDTH = 1080;
export const HEIGHT = 1920;
export const FPS = 24;
export const FRAME_COUNT = 2099;

const shots = timeline.shots;
const clamp = (n, low, high) => Math.max(low, Math.min(high, n));
const smooth = (n) => {
  const t = clamp(n, 0, 1);
  return t * t * (3 - 2 * t);
};
const esc = (s) => String(s).replaceAll('&', '&amp;').replaceAll('<', '&lt;').replaceAll('>', '&gt;').replaceAll('"', '&quot;');

const cast = {
  RIAN: { shirt: '#65866a', shade: '#46634c', skin: '#ad7454', hair: '#29282a', pants: '#525b60', shape: 'long' },
  JOKO: { shirt: '#80634f', shade: '#604a3c', skin: '#a86c50', hair: '#39322d', pants: '#403b34', shape: 'round' },
  WARGA: { shirt: '#a3634c', shade: '#784636', skin: '#b77c5e', hair: '#312722', pants: '#4c443c', shape: 'square' },
  WARGA2: { shirt: '#75837a', shade: '#4e6259', skin: '#bd8766', hair: '#302923', pants: '#44443d', shape: 'soft' },
};

function shotForFrame(frame) {
  let low = 0;
  let high = shots.length - 1;
  while (low <= high) {
    const mid = (low + high) >> 1;
    if (frame < shots[mid].start_frame) high = mid - 1;
    else if (frame >= shots[mid].end_frame) low = mid + 1;
    else return shots[mid];
  }
  return null;
}
function actor(id, x, ground, scale, frame, pose, expression, progress = 0) {
  const c = cast[id];
  const walking = pose === 'walk';
  const phase = frame / 7 + x * 0.013;
  const gait = walking ? Math.sin(phase) * 17 : 0;
  const breath = Math.sin(frame / 115 + (id === 'RIAN' ? 0.7 : 1.5)) * (walking ? 2.4 : 2.2);
  const blinkPhase = (frame + (id === 'RIAN' ? 24 : 59)) % 131;
  const blink = blinkPhase > 126 ? 0.14 : 1;
  const gaze = expression === 'look-ledger' ? 13 : expression === 'avoid' ? -13 : expression === 'confident' ? 5 : 0;
  const headTilt = expression === 'embarrassed' ? 9 : expression === 'curious' ? -5 : 0;

  let armL = 'M-74-486 Q-124-395 -123-282';
  let armR = 'M74-486 Q124-395 123-282';
  let wristL = [-123, -282];
  let wristR = [123, -282];
  let posture = '';

  if (walking) {
    const swing = Math.sin(phase + Math.PI) * 15;
    armL = `M-74-486 Q-124-395 ${(-123 + swing).toFixed(1)} -282`;
    armR = `M74-486 Q124-395 ${(123 - swing).toFixed(1)} -282`;
    wristL = [-123 + swing, -282];
    wristR = [123 - swing, -282];
    posture = `rotate(${(Math.sin(phase) * 1.6).toFixed(2)} 0 -420)`;
  } else if (pose === 'gesture') {
    const lift = Math.sin(Math.PI * clamp(progress, 0, 1));
    const handX = 137 + 43 * lift;
    const handY = -385 - 110 * lift;
    armR = `M74-486 Q145-411 ${handX.toFixed(1)} ${handY.toFixed(1)}`;
    wristR = [handX, handY];
  } else if (pose === 'pay' || pose === 'handoff') {
    const reach = smooth(progress);
    const rightX = 113 + 91 * reach;
    const leftX = -110 - 64 * reach;
    armR = `M74-486 Q147-397 ${rightX.toFixed(1)} -349`;
    wristR = [rightX, -349];
    armL = `M-74-486 Q-142-393 ${leftX.toFixed(1)} -348`;
    wristL = [leftX, -348];
  } else if (pose === 'ledger' || pose === 'write') {
    armR = 'M74-486 Q140-394 155-329';
    wristR = [155, -329];
    armL = 'M-74-486 Q-139-395 -144-324';
    wristL = [-144, -324];
  } else if (pose === 'phone') {
    armR = 'M74-486 Q137-394 105-328';
    wristR = [105, -328];
  } else if (pose === 'coffee') {
    armR = 'M74-486 Q137-410 156-343';
    wristR = [156, -343];
  } else if (pose === 'avoid') {
    armR = 'M74-486 Q152-405 131-326';
    wristR = [131, -326];
    posture = 'rotate(-6 0 -420)';
  } else if (pose === 'stand') {
    armR = 'M74-486 Q139-378 160-315';
    wristR = [160, -315];
  } else if (pose === 'embarrassed') {
    armR = 'M74-486 Q145-421 119-375';
    wristR = [119, -375];
    posture = 'rotate(7 0 -420)';
  }

  const arm = (d, sleeve, wrist, key) => `<path data-arm="${key}" d="${d}" fill="none" stroke="#463b34" stroke-width="94" stroke-linecap="round"/><path d="${d}" fill="none" stroke="${sleeve}" stroke-width="76" stroke-linecap="round"/><ellipse cx="${wrist[0]}" cy="${wrist[1]}" rx="37" ry="29" fill="${c.skin}" stroke="#754d3b" stroke-width="7"/>`;
  const shirtHem = id === 'JOKO'
    ? '<path d="M-137-505 Q0-465 137-505 L155-218 Q0-187-155-218Z" fill="#403a32" opacity=".78"/><path d="M-122-488 Q0-457 122-488" fill="none" stroke="#b29370" stroke-width="7"/>'
    : '';
  const apron = id === 'JOKO'
    ? '<path d="M-98-470 Q0-438 98-470 L84-229 Q0-208-84-229Z" fill="#544538" stroke="#40372f" stroke-width="8"/><path d="M-60-400h120v8H-60Z" fill="#8b7055" opacity=".8"/>'
    : '';
  const scarf = '';
  const legs = id === 'RIAN'
    ? `<path d="M-101-247Q0-219 101-247L91-130Q44-113 4-134-43-112-92-132Z" fill="${c.pants}" stroke="#363b3d" stroke-width="11" stroke-linejoin="round"/><g transform="rotate(${gait.toFixed(1)} -57 -140)"><path d="M-82-139Q-59-132-34-143L-28-24Q-30-13-46-11L-82-20Q-94-75-82-139Z" fill="${c.skin}" stroke="#815841" stroke-width="7" stroke-linejoin="round"/><path d="M-91-18Q-48-37-10-12L-8 8h-91Z" fill="#6e573f" stroke="#342f29" stroke-width="8"/><path d="M-77-18l23-22m27 22 17-24" stroke="#b48a62" stroke-width="8" stroke-linecap="round"/></g><g transform="rotate(${(-gait).toFixed(1)} 57 -140)"><path d="M34-143Q58-132 82-139 94-75 82-20L46-11Q30-13 28-24Z" fill="${c.skin}" stroke="#815841" stroke-width="7" stroke-linejoin="round"/><path d="M10-12Q48-37 91-18l95 26H92Z" fill="#6e573f" stroke="#342f29" stroke-width="8"/><path d="M106-18l22-22m27 22 17-24" stroke="#b48a62" stroke-width="8" stroke-linecap="round"/></g>`
    : `<g transform="rotate(${gait.toFixed(1)} -27 -219)"><path d="M-47-229L-7-229L-10-129L-22-12Q-24-2-36-2H-53Q-62-8-56-25L-47-145Z" fill="${c.pants}" stroke="#393832" stroke-width="8" stroke-linejoin="round"/></g><g transform="rotate(${(-gait).toFixed(1)} 27 -219)"><path d="M7-229L47-229L56-145L62-25Q68-8 57-2H39Q27-2 25-12L10-129Z" fill="${c.pants}" stroke="#393832" stroke-width="8" stroke-linejoin="round"/></g><path d="M-169-13q-15 4-18 15h111q15-4 12-16l-12-13Zm169 11q1 15 16 17h111l-4-13q-4-13-20-15l-78-4Z" fill="#57483b" stroke="#342f29" stroke-width="6"/><path d="M-77-15l23-22m27 22 17-24M106-15l22-22m27 22 17-24" stroke="#b48a62" stroke-width="7" stroke-linecap="round"/>`;

  return `<g data-actor="${id}" data-pose="${pose}" transform="translate(${x} ${ground + breath}) scale(${scale})" style="isolation:isolate">
    <ellipse cx="0" cy="-13" rx="155" ry="31" fill="#211c18" opacity=".27" filter="url(#softShadow)"/>
    <g transform="${posture}">
      ${legs}
      <path d="M-126-502 Q0-535 126-502 L145-237 Q0-198-145-237Z" fill="${c.shirt}" stroke="#463d34" stroke-width="12" stroke-linejoin="round"/>
      <path d="M-95-478 Q0-501 95-478 L112-258 Q0-232-112-258Z" fill="${c.shade}" opacity=".52"/>
      <path d="M-48-512 0-469l47-43" fill="#d0c3a4" stroke="#4a473e" stroke-width="7" stroke-linejoin="round"/>
      ${id === 'JOKO' ? shirtHem + apron : ''}
      ${arm(armL, c.shirt, wristL, 'left')}
      ${arm(armR, c.shirt, wristR, 'right')}
      <path d="M-82-544 Q-98-653 0-670 Q100-657 82-544 L62-492Q0-469-62-492Z" fill="${c.skin}" stroke="#704a38" stroke-width="10"/>
      <path d="M-82-621 Q-73-688 4-689 Q82-681 84-618 L58-641 Q27-653 7-634 Q-24-611-82-621Z" fill="${c.hair}"/>
      ${id === 'JOKO' ? '<path d="M-67-634q-1-37 24-46m77 5q18 22 14 47" fill="none" stroke="#716557" stroke-width="15" opacity=".56"/>' : '<path d="M-77-624q10-44 42-44l-15 43 45-43 3 43 40-34 22 36" fill="'+c.hair+'"/>'}
      <path d="M-55-618 Q-39-629-23-618 M22-618Q39-629 55-618" fill="none" stroke="#4a352b" stroke-width="10" stroke-linecap="round"/>
      <ellipse cx="${-39 + gaze}" cy="-597" rx="13" ry="${9 * blink}" fill="#312820"/>
      <ellipse cx="${41 + gaze}" cy="-597" rx="13" ry="${9 * blink}" fill="#312820"/>
      <path d="M0-602Q-5-576 6-573" fill="none" stroke="#805440" stroke-width="8" stroke-linecap="round"/>
      ${expression === 'smile' || expression === 'chuckle' ? '<path d="M-32-551Q0-526 34-551" fill="none" stroke="#633e34" stroke-width="9" stroke-linecap="round"/>' : expression === 'gasp' || expression === 'surprised' ? '<ellipse cx="0" cy="-550" rx="16" ry="23" fill="#512f2c"/>' : expression === 'deadpan' ? '<path d="M-27-547H28" stroke="#633e34" stroke-width="9" stroke-linecap="round"/>' : '<path d="M-25-551Q0-540 25-551" fill="none" stroke="#633e34" stroke-width="8" stroke-linecap="round"/>'}
      <path d="M-71-490Q0-466 72-490" fill="none" stroke="#342d28" stroke-width="8"/>
      ${scarf}
    </g>
  </g>`;
}

function house(x, y, width, wall, roof) {
  return `<g transform="translate(${x} ${y})"><path d="M0 113L${width / 2} 3 ${width} 113v440H0Z" fill="${wall}" stroke="#59483a" stroke-width="8"/><path d="M-28 115L${width / 2}-31 ${width + 28} 115l-18 17L${width / 2} 5 18 132Z" fill="${roof}" stroke="#45382e" stroke-width="9"/><path d="M${width * .15} 202h140v174H${width * .15}Z" fill="#52675f" stroke="#5a4735" stroke-width="11"/><path d="M${width * .15 + 70} 202v174" stroke="#d6c39e" stroke-width="7"/></g>`;
}

function background(frame, progress) {
  const sway = Math.sin(frame / 90) * 8;
  const push = smooth(progress) * 18;
  return `<g data-depth="far" transform="translate(${-push * .16} 0)">
    <rect width="1080" height="1920" fill="url(#sky)"/>
    <circle cx="845" cy="260" r="115" fill="#f0c687" opacity=".5"/>
    <path d="M0 765Q270 653 533 753T1080 725V1150H0Z" fill="#82917a"/>
    ${house(-155, 386, 454, '#c6ad87', '#635240')}
    ${house(780, 375, 474, '#b89e7b', '#544536')}
    <path d="M0 1074Q535 1037 1080 1077v843H0Z" fill="#655442"/>
    <path d="M0 1161Q512 1114 1080 1169v751H0Z" fill="#b6946c"/>
    <g transform="translate(${54 + sway} 869)" fill="#456249"><path d="M0 0q-7-194 23-340M11-158q-98-92-73-159 87 5 96 109m-4-44q58-121 128-121 5 90-104 153m-21-53q-76-93-151-69 14 88 164 124" stroke="#564536" stroke-width="26"/></g>
    <path d="M-20 521Q280 483 562 515T1115 501" fill="none" stroke="#393b36" stroke-width="9"/>
  </g>
  <g data-depth="warung" transform="translate(${push * .36} 0)">
    <path d="M63 694H1018L921 506H171Z" fill="#624a34" stroke="#44362b" stroke-width="17"/>
    <path d="M112 516H970V1010H112Z" fill="#ad7950" stroke="#493a2d" stroke-width="15"/>
    <path d="M139 544H943V992H139Z" fill="#c99c69"/>
    <rect x="241" y="587" width="599" height="134" rx="6" fill="#ede0c4" stroke="#594631" stroke-width="11"/>
    <text x="540" y="644" text-anchor="middle" font-family="Georgia,serif" font-size="31" font-weight="700" fill="#44362a">WARUNG</text>
    <text x="540" y="687" text-anchor="middle" font-family="Georgia,serif" font-size="31" font-weight="700" fill="#44362a">PAK JOKO</text>
    <path d="M142 835H941M142 982H941" stroke="#694b32" stroke-width="17"/>
    <path d="M0 1017H1080" stroke="#48382b" stroke-width="23"/>
    <path d="M80 1042v534m921-534v534" stroke="#5a402e" stroke-width="31"/>
    <g opacity=".26"><path d="M65 1166Q540 1102 1020 1160" stroke="#573d29" stroke-width="28"/></g>
  </g>`;
}

function counter() {
  return `<g data-depth="counter"><path d="M95 1196Q540 1150 985 1196V1325H95Z" fill="#815839" stroke="#44352a" stroke-width="16"/><path d="M120 1216Q540 1181 960 1216" fill="none" stroke="#bf9365" stroke-width="13"/><path d="M150 1325v233m780-233v233" stroke="#513c2b" stroke-width="27"/></g>`;
}

function coffee(x, y, scale = 1, filled = true) {
  return `<g data-prop="coffee-glass" transform="translate(${x} ${y}) scale(${scale})"><ellipse cy="1" rx="39" ry="12" fill="#34251d" opacity=".3"/><path d="M-30-78H30L24-7Q0 7-24-7Z" fill="#eee4ce" stroke="#6d5944" stroke-width="7"/><path d="M-22-44H22L18-12Q0-5-18-12Z" fill="${filled ? '#4b3023' : '#e3c388'}"/><path d="M30-63Q52-66 50-45 49-31 28-32" fill="none" stroke="#eee4ce" stroke-width="9"/><path d="M-36-82H36" stroke="#fff5dc" stroke-width="8" stroke-linecap="round"/></g>`;
}

function ledger(x, y, reveal, pageTurn, scale = 1) {
  const turn = smooth(pageTurn);
  return `<g data-prop="ledger" data-page-turn="${turn.toFixed(3)}" transform="translate(${x} ${y}) rotate(-4) scale(${scale})">
    <path d="M-185-112Q0-145 185-112V101Q0 133-185 101Z" fill="#59412d" stroke="#332920" stroke-width="13"/>
    <path d="M-171-101Q-85-120 0-101V88Q-88 69-171 91Z" fill="#e3d4b4" stroke="#9a8261" stroke-width="6"/>
    <path d="M2-101Q89-120 171-101V91Q89 69 2 88Z" fill="#eee2c5" stroke="#9a8261" stroke-width="6"/>
    <path d="M-139-62H-26m-113 38h113m-113 38h113m30-76h111m-111 38h111m-111 38h111" stroke="#9d8666" stroke-width="5" opacity=".7"/>
    ${reveal ? `<text x="15" y="-56" text-anchor="middle" font-family="Georgia,serif" font-size="20" font-weight="700" fill="#563c2b">CATATAN UTANG</text><text x="86" y="7" text-anchor="middle" font-family="Georgia,serif" font-size="19" font-weight="700" fill="#342920">RIAN</text>${reveal === 'gorengan' ? '<text x="83" y="41" text-anchor="middle" font-family="Georgia,serif" font-size="16" font-weight="700" fill="#7f382d">GORENGAN</text>' : ''}` : ''}
    <path d="M0-105V92" stroke="#664c36" stroke-width="6"/>
    ${turn > 0.05 && turn < .98 ? `<path d="M0-99Q${(-128 * turn).toFixed(1)} -37 0 88Q${(80 * (1 - turn)).toFixed(1)} 46 0-99Z" fill="#f0e4c9" stroke="#a58d6a" stroke-width="5"/>` : ''}
  </g>`;
}

function ledgerHands(x, ground, scale = 1) {
  const leftX = x - 144 * scale;
  const rightX = x + 155 * scale;
  const handY = ground - 329 * scale;
  return `<g data-contact="JOKO-ledger-grip"><ellipse cx="${leftX}" cy="${handY}" rx="${31 * scale}" ry="${23 * scale}" fill="#a96f52" stroke="#754b3b" stroke-width="6"/><ellipse cx="${rightX}" cy="${handY}" rx="${31 * scale}" ry="${23 * scale}" fill="#a96f52" stroke="#754b3b" stroke-width="6"/></g>`;
}

function fritters(x, y, count = 3) {
  return `<g data-prop="gorengan-plate" transform="translate(${x} ${y})"><ellipse cy="16" rx="151" ry="47" fill="#ddd3bd" stroke="#736651" stroke-width="10"/><ellipse cy="6" rx="127" ry="31" fill="#a56432"/>${Array.from({ length: count }, (_, i) => { const a = [-73, 0, 73][i]; return `<path d="M${a - 42} 6q-24-13-9-34 24-25 54-5 20 15 1 37-25 16-46 2Z" fill="#cc823c" stroke="#8a4f28" stroke-width="6"/><path d="M${a - 24} -18q11-10 23-3" fill="none" stroke="#e9b366" stroke-width="6" stroke-linecap="round"/>`; }).join('')}</g>`;
}

function phone(x, y, dead = false) {
  return `<g data-prop="phone" data-state="${dead ? 'screen-off' : 'fictional-transfer'}" transform="translate(${x} ${y}) rotate(-7)"><rect x="-61" y="-101" width="122" height="204" rx="19" fill="#282c2c" stroke="#151918" stroke-width="9"/><rect x="-48" y="-79" width="96" height="155" rx="8" fill="${dead ? '#111617' : '#dce8d9'}"/>${dead ? '' : '<text x="0" y="-15" text-anchor="middle" font-size="14" font-weight="700" fill="#315641">TRANSFER</text><text x="0" y="17" text-anchor="middle" font-size="18" font-weight="700" fill="#315641">BERHASIL</text>'}<circle cy="89" r="6" fill="#858b83"/></g>`;
}

function cash(x, y) {
  return `<g data-prop="cash" transform="translate(${x} ${y}) rotate(-8)"><rect x="-65" y="-38" width="130" height="75" rx="8" fill="#d2bf8c" stroke="#796747" stroke-width="6"/><ellipse rx="23" ry="18" fill="none" stroke="#8c7851" stroke-width="5"/><path d="M-53-21h16m75 44h15" stroke="#806c49" stroke-width="4"/></g>`;
}

function resident(x, ground, scale, frame, pose, expression, progress = 0) {
  return actor('WARGA', x, ground, scale, frame, pose, expression, progress);
}

function setAction(shot, frame, progress) {
  const id = Number(shot.id);
  const pulse = smooth(progress);
  const group = [];
  const rian = (x = 330, pose = 'idle', face = 'neutral', scale = 0.76) => group.push(actor('RIAN', x, 1460, scale, frame, pose, face, progress));
  const joko = (x = 745, pose = 'idle', face = 'neutral', scale = 0.78) => group.push(actor('JOKO', x, 1460, scale, frame, pose, face, progress));
  const twoShot = () => { rian(); joko(); };
  const food = (n = 3) => group.push(fritters(536, 1140, n));
  const book = (reveal = false, turning = 0) => group.push(ledger(543, 1146, reveal, turning));

  if (id <= 2) { twoShot(); group.push(coffee(557, 1124)); }
  else if (id === 3) rian(540, 'idle', 'curious', 1.02);
  else if (id === 4) { rian(330, 'pay', 'neutral'); joko(735, 'handoff', 'deadpan'); group.push(cash(531, 1182)); }
  else if (id === 5) { rian(330); joko(735, 'phone', 'deadpan'); group.push(phone(817, 1110)); }
  else if (id === 6) { rian(318); resident(748, 1462, 0.76, frame, 'avoid', 'avoid'); }
  else if (id === 7) { joko(540, 'idle', 'deadpan', 1.05); group.push(coffee(653, 1179)); }
  else if (id === 8 || id === 9) { twoShot(); resident(534, 1463, 0.52, frame, 'gesture', 'smile', progress); }
  else if (id === 10 || id === 11) { rian(332, 'idle', 'curious'); resident(733, 1462, 0.8, frame, 'gesture', 'smile', progress); }
  else if (id === 12) rian(540, 'idle', 'curious', 1.03);
  else if (id === 13) { group.push(coffee(540, 1120, 1.6)); }
  else if (id === 14 || id === 15) { joko(540, id === 15 ? 'ledger' : 'idle', 'neutral', 1.02); if (id === 15) { book(false, 0); group.push(ledgerHands(540, 1460, 1.02)); } }
  else if (id === 16) { rian(335, 'idle', 'curious'); joko(746, 'ledger', 'curious'); group.push(ledger(746, 1170, false, 0), ledgerHands(746, 1460, 0.78)); }
  else if (id === 17) { joko(540, 'ledger', 'deadpan', 0.98); book(progress > 0.24 ? 'heading' : false, 0); group.push(ledgerHands(540, 1460, 0.98)); }
  else if (id === 18) { twoShot(); resident(535, 1460, 0.62, frame, 'gesture', 'surprised', progress); }
  else if (id === 19) { rian(335, 'pay', 'neutral'); joko(745, 'idle', 'deadpan'); food(3); }
  else if (id === 20) { rian(335, 'pay', 'neutral'); joko(745); food(1); }
  else if (id === 21) { resident(540, 1460 - 105 * pulse, 0.86, frame, 'stand', 'neutral'); }
  else if (id === 22) { resident(540 + 260 * pulse, 1460, 0.8, frame, 'walk', 'neutral', progress); }
  else if (id === 23) { resident(540, 1460, 0.88, frame, 'phone', 'avoid'); group.push(phone(618, 1127, false)); }
  else if (id === 24) { group.push(phone(540, 1084, true)); }
  else if (id === 25) rian(540, 'idle', 'confident', 1.03);
  else if (id === 26) { rian(410, 'pay', 'confident'); joko(745, 'coffee', 'neutral'); group.push(coffee(867, 1124)); group.push(cash(618, 1180)); }
  else if (id === 27) { joko(540, 'ledger', 'deadpan', 1.0); book(false, pulse); group.push(ledgerHands(540, 1460)); }
  else if (id === 28) { joko(540, 'ledger', 'deadpan', 1.0); book(false, 0); if (progress > 0.32) book('name', 0); group.push(ledgerHands(540, 1460)); }
  else if (id === 29) { rian(540, 'idle', 'look-ledger', 1.03); }
  else if (id === 30) { joko(540, 'ledger', 'deadpan', 1.0); book(progress > 0.18 ? 'gorengan' : 'name', 0); group.push(ledgerHands(540, 1460)); }
  else if (id === 31) rian(540, 'embarrassed', 'embarrassed', 1.05);
  else if (id === 32) { rian(356, 'idle', 'embarrassed', 0.67); joko(731, 'write', 'deadpan', 0.68); group.push(ledger(760, 1234, 'gorengan', pulse, 0.68), ledgerHands(731, 1460, 0.68)); }

  return group.join('');
}

function shotCamera(shot, progress) {
  const id = Number(shot.id);
  const close = new Map([
    [3, 1.18], [4, 1.28], [5, 1.28], [7, 1.18], [12, 1.18], [13, 1.38],
    [15, 1.22], [17, 1.28], [24, 1.34], [27, 1.2], [28, 1.32], [30, 1.34],
  ]).get(id) ?? (id === 32 ? 1.14 : 1);
  const pullback = id === 32 ? 0.13 * smooth(progress) : 0;
  const pan = id === 22 ? 140 * smooth(progress) : id === 32 ? -32 * smooth(progress) : 0;
  return `translate(${540 + pan} 960) scale(${close - pullback}) translate(-540 -960)`;
}

export function describeShortFrame(frame) {
  if (!Number.isInteger(frame) || frame < 0 || frame >= FRAME_COUNT) {
    throw new RangeError(`Frame must be in [0, ${FRAME_COUNT})`);
  }
  const shot = shotForFrame(frame);
  if (!shot) throw new Error(`No shot contains frame ${frame}`);
  return {
    frame,
    shotId: shot.id,
    cue: shot.cue,
    startFrame: shot.start_frame,
    endFrame: shot.end_frame,
    progress: (frame - shot.start_frame) / Math.max(1, shot.end_frame - shot.start_frame - 1),
  };
}

export function renderShortFrameSvg(frame) {
  const state = describeShortFrame(frame);
  const shot = shots[Number(state.shotId) - 1];
  const progress = clamp(state.progress, 0, 1);
  const camera = shotCamera(shot, progress);
  const actions = setAction(shot, frame, progress);
  const isLedgerReveal = [17, 28, 30, 32].includes(Number(shot.id));
  return `<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="${WIDTH}" height="${HEIGHT}" viewBox="0 0 ${WIDTH} ${HEIGHT}" role="img" aria-label="EP001 Shorts shot ${esc(shot.id)}; cue ${esc(shot.cue)}; frame ${frame}">
<title>Warung Paling Canggih di Gang Kami — Short EP001 — shot ${esc(shot.id)}</title>
<defs>
  <linearGradient id="sky" x2="0" y2="1"><stop stop-color="#849b9a"/><stop offset=".7" stop-color="#dfc69b"/><stop offset="1" stop-color="#e8d5b2"/></linearGradient>
  <linearGradient id="shade" x2="0" y2="1"><stop stop-color="#211d1a" stop-opacity="0"/><stop offset="1" stop-color="#211d1a" stop-opacity=".2"/></linearGradient>
  <radialGradient id="vignette"><stop offset=".63" stop-color="#161d1c" stop-opacity="0"/><stop offset="1" stop-color="#161d1c" stop-opacity=".23"/></radialGradient>
  <filter id="softShadow" x="-70%" y="-100%" width="240%" height="320%"><feGaussianBlur stdDeviation="12"/></filter>
</defs>
<rect width="1080" height="1920" fill="#cfb68f"/>
<g data-camera="authored-portrait" transform="${camera}">
    ${background(frame, progress)}
    ${counter()}
    <path data-depth="contact-ground" d="M0 1374Q540 1335 1080 1374V1920H0Z" fill="#937451" opacity=".32"/>
  <g data-depth="actors-and-contact">${actions}</g>
  <rect width="1080" height="1920" fill="url(#shade)" pointer-events="none"/>
  <rect width="1080" height="1920" fill="url(#vignette)" pointer-events="none"/>
</g>
${isLedgerReveal ? '<g data-overlay="ledger-safe-zone" opacity="0" aria-hidden="true"/>' : ''}
<metadata>{"episode":"EP001","shot":"${esc(shot.id)}","frame":${frame},"cue":"${esc(shot.cue)}","timeline":"provisional-ASR"}</metadata>
</svg>`;
}
