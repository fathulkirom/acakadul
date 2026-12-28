import test from 'node:test';
import assert from 'node:assert/strict';
import { gestureForActor, renderFrameSvg, resolveFrame, stagingEvents, timeline, visemeAtFrame, wardrobeAtFrame, wheelAngleFromDistance } from './render-frame.mjs';

test('resolves every absolute EP001 frame to its authoritative subshot and plate', () => {
  let covered = 0;
  const usedPlates = new Set();
  for (let frame = 0; frame < timeline.frame_count; frame += 1) {
    const state = resolveFrame(frame);
    assert.ok(state.shot.start_frame <= frame && frame < state.shot.end_frame);
    assert.equal(state.plate.id, state.shot.visual_2d.plate);
    assert.ok(state.progress >= 0 && state.progress <= 1);
    usedPlates.add(state.plate.id);
    covered += 1;
  }
  assert.equal(covered, 12960);
  assert.equal(usedPlates.size, 60);
});

test('renders one structurally valid 1080p layered SVG for every authored subshot', () => {
  assert.equal(timeline.subshots.length, 134);
  for (const shot of timeline.subshots) {
    const frame = Math.floor((shot.start_frame + shot.end_frame - 1) / 2);
    const resolved = resolveFrame(frame);
    const svg = renderFrameSvg(frame);
    assert.equal(resolved.shot.id, shot.id, `${shot.id} midpoint resolves to its own shot`);
    assert.match(svg, /<svg[^>]+width="1920" height="1080" viewBox="0 0 1920 1080"/);
    assert.match(svg, new RegExp(`<title>ACAKADUL EP001 ${shot.id} frame ${frame}</title>`));
    for (const depth of ['sky', 'distant', 'buildings', 'ground', 'props', 'actors', 'foreground']) {
      assert.match(svg, new RegExp(`data-depth="${depth}"`), `${shot.id} includes ${depth} depth`);
    }
    const tags = svg.match(/<\/?[A-Za-z][^<>]*?>/g) ?? [];
    const stack = [];
    for (const tag of tags) {
      if (tag.startsWith('<?') || tag.startsWith('<!')) continue;
      const name = tag.slice(tag.startsWith('</') ? 2 : 1).match(/^[\w:-]+/)?.[0];
      assert.ok(name, `${shot.id} has a readable SVG tag: ${tag}`);
      if (tag.startsWith('</')) assert.equal(stack.pop(), name, `${shot.id} closes ${name}`);
      else if (!tag.endsWith('/>')) stack.push(name);
    }
    assert.deepEqual(stack, [], `${shot.id} SVG is balanced`);
  }
});

test('emits the correct authored 1080p scene at all 12,960 timeline frames', () => {
  for (let frame = 0; frame < timeline.frame_count; frame += 1) {
    const shot = resolveFrame(frame).shot;
    const svg = renderFrameSvg(frame);
    assert.ok(svg.startsWith('<?xml version="1.0" encoding="UTF-8"?>\n<svg '), `frame ${frame} has an SVG document`);
    assert.ok(svg.includes('width="1920" height="1080" viewBox="0 0 1920 1080"'), `frame ${frame} is 1080p`);
    assert.ok(svg.includes(`<title>ACAKADUL EP001 ${shot.id} frame ${frame}</title>`), `frame ${frame} renders ${shot.id}`);
  }
});

test('preserves half-open boundaries and rejects frames outside the film', () => {
  assert.equal(resolveFrame(0).shot.id, 'SH001.01');
  assert.equal(resolveFrame(12959).shot.id, 'SH081.01');
  assert.throws(() => resolveFrame(-1), RangeError);
  assert.throws(() => resolveFrame(12960), RangeError);
  assert.throws(() => resolveFrame(1.5), RangeError);
});

test('applies authored layered tracking, push and pullback while keeping locked shots still', () => {
  const depthNames = ['sky', 'distant', 'buildings', 'ground', 'props', 'actors', 'foreground'];
  const layerTransforms = (frame) => {
    const svg = renderFrameSvg(frame);
    return Object.fromEntries(depthNames.map((depth) => {
      const match = svg.match(new RegExp(`<g data-depth="${depth}" transform="([^"]+)"`));
      assert.ok(match, `frame ${frame} includes ${depth} camera layer`);
      const tx = Number(match[1].match(/^translate\((-?[\d.]+)/)?.[1]);
      const scale = Number(match[1].match(/scale\(([\d.]+)/)?.[1]);
      assert.ok(Number.isFinite(tx) && Number.isFinite(scale), `frame ${frame} has finite ${depth} transform`);
      return [depth, { tx, scale }];
    }));
  };

  const movingShots = timeline.subshots.filter((shot) => shot.visual_2d.camera !== 'locked');
  assert.ok(movingShots.length >= 7, 'timeline retains the authored camera moves and SC01 audio-led coverage');
  for (const shot of movingShots) {
    const start = layerTransforms(shot.start_frame);
    const end = layerTransforms(shot.end_frame - 1);
    const camera = shot.visual_2d.camera.toLowerCase();
    if (camera.includes('track')) {
      assert.notEqual(start.sky.tx, end.sky.tx, `${shot.id} tracking moves the camera through time`);
      assert.ok(Math.abs(start.foreground.tx - end.foreground.tx) > Math.abs(start.sky.tx - end.sky.tx), `${shot.id} tracks near layers farther than distant layers`);
    } else if (camera.includes('push')) {
      assert.ok(end.foreground.scale > end.sky.scale, `${shot.id} push scales near layers more than distant layers`);
      assert.ok(end.foreground.scale > start.foreground.scale, `${shot.id} push grows through the shot`);
    } else if (camera.includes('pullback')) {
      assert.ok(end.foreground.scale < end.sky.scale, `${shot.id} pullback contracts near layers more than distant layers`);
    } else {
      assert.fail(`${shot.id} has unsupported camera intent ${shot.visual_2d.camera}`);
    }
  }

  assert.deepEqual(layerTransforms(8), layerTransforms(39), 'locked SC01 wheel insert keeps every depth transform stationary');
});

test('emits balanced planar SVG with identity-specific cast on representative frames', () => {
  const samples = [
    [1200, 'DAMAR'], [3880, 'RATIH'], [600, 'RIAN'],
    [960, 'JOKO'], [2040, 'RT'], [4120, 'NISA'],
  ];
  for (const [frame, actor] of samples) {
    const svg = renderFrameSvg(frame);
    assert.match(svg, /^<\?xml version="1\.0" encoding="UTF-8"\?>\n<svg /);
    assert.match(svg, new RegExp(`<g data-actor="${actor}"`));
    for (const depth of ['sky', 'distant', 'buildings', 'ground', 'props', 'actors', 'foreground']) {
      assert.match(svg, new RegExp(`data-depth="${depth}"`));
    }

    const stack = [];
    const tags = svg.match(/<\/?[A-Za-z][^<>]*?>/g) ?? [];
    for (const tag of tags) {
      if (tag.startsWith('<?') || tag.startsWith('<!')) continue;
      const name = tag.slice(tag.startsWith('</') ? 2 : 1).match(/^[\w:-]+/)?.[0];
      assert.ok(name, `unreadable SVG tag at frame ${frame}: ${tag}`);
      if (tag.startsWith('</')) assert.equal(stack.pop(), name, `unbalanced SVG at frame ${frame}`);
      else if (!tag.endsWith('/>')) stack.push(name);
    }
    assert.deepEqual(stack, [], `unclosed SVG tags at frame ${frame}`);
  }
  assert.match(renderFrameSvg(1200), /#42647c/, 'Damar retains the D0 polo palette');
  assert.match(renderFrameSvg(4500), /#6b7071/, 'Damar changes to the specified S04 gray polo');
});

test('SH014.01 stages four distinct seated customers and four coffee orders', () => {
  const svg = renderFrameSvg(1640);
  for (const actor of ['DAMAR', 'JOKO', 'RIAN', 'RT']) {
    assert.match(svg, new RegExp(`<g data-actor="${actor}" data-pose="seated"`));
  }
  assert.equal((svg.match(/data-order="\d"/g) ?? []).length, 4);
  assert.match(svg, /data-set="four-seated-places"/);
});

test('S04 keeps the family seated and stages Nisa through the bedroom exit', () => {
  const conversation = renderFrameSvg(4100);
  for (const actor of ['DAMAR', 'RATIH', 'NISA']) {
    assert.match(conversation, new RegExp(`<g data-actor="${actor}" data-pose="seated"`));
  }
  assert.match(conversation, /data-prop="family-dining-table"/);
  assert.match(conversation, /data-set="dining-bedroom-door"/);

  const exitStart = renderFrameSvg(4512);
  const exitEnd = renderFrameSvg(4607);
  for (const actor of ['DAMAR', 'RATIH']) {
    assert.match(exitStart, new RegExp(`<g data-actor="${actor}" data-pose="seated"`));
    assert.match(exitEnd, new RegExp(`<g data-actor="${actor}" data-pose="seated"`));
  }
  assert.match(exitStart, /<g data-actor="NISA" data-pose="standing" transform="translate\(1450\.00/);
  assert.match(exitEnd, /<g data-actor="NISA" data-pose="standing" transform="translate\(1840\.00/);
  assert.match(exitStart, /<g data-actor="DAMAR" data-pose="seated" transform="translate\(700\.00/);
  assert.match(exitEnd, /<g data-actor="DAMAR" data-pose="seated" transform="translate\(700\.00/);
  assert.match(exitStart, /data-set="dining-bedroom-door" data-state="closed"/);
  assert.match(exitEnd, /data-set="dining-bedroom-door" data-state="open"/);
});

test('SH028 ledger stays supported while Ratih slides it through authored contact frames', () => {
  const samples = [
    [5033, 'resting', false], [5034, 'resting', true],
    [5040, 'sliding', true], [5052, 'sliding', true],
    [5064, 'settled', true], [5075, 'settled', true], [5076, 'settled', false],
  ];
  for (const [frame, state, contact] of samples) {
    const svg = renderFrameSvg(frame);
    assert.match(svg, new RegExp(`<g data-prop="ledger-book" data-state="${state}" data-supported="table" data-owner="RATIH"`));
    assert.equal(svg.includes('data-contact="ledger-close-grip"'), false);
    assert.equal(svg.includes('data-contact="ledger-slide-grip"'), contact);
  }
  assert.match(renderFrameSvg(5040), /data-prop="ledger-book"[^>]*transform="translate\(0\.00 0\)"/);
  assert.match(renderFrameSvg(5064), /data-prop="ledger-book"[^>]*transform="translate\(240\.00 0\)"/);
});

test('SH031 Damar closes the same table-supported ledger before the face hold', () => {
  for (const [frame, state, contact] of [[5544, 'closing', true], [5604, 'closing', true], [5663, 'closing', true], [5664, 'closed', false], [5759, 'closed', false]]) {
    const svg = renderFrameSvg(frame);
    assert.match(svg, new RegExp(`<g data-prop="ledger-book" data-state="${state}" data-supported="table" data-owner="DAMAR"`));
    assert.equal(svg.includes('data-contact="ledger-close-grip"'), contact, `frame ${frame}`);
  }
  assert.match(renderFrameSvg(5544), /data-prop="ledger-book" data-state="closing"[^>]*data-hinge-degrees="0\.00/);
  assert.match(renderFrameSvg(5663), /data-hinge-degrees="167\.9\d/);
  assert.match(renderFrameSvg(5664), /data-state="closed-cover" opacity="1\.000"/);
});

test('wide WARUNG_GROUP actors keep separated authored screen lanes', () => {
  const svg = renderFrameSvg(12888);
  const positions = [...svg.matchAll(/data-actor="[A-Z0-9]+" data-pose="standing" transform="translate\(([\d.]+) /g)]
    .map((match) => Number(match[1]));
  assert.ok(positions.length >= 6);
  for (let i = 1; i < 6; i += 1) assert.ok(positions[i] - positions[i - 1] >= 230);
});

test('keys Damar wardrobe to authored story-day frame intervals', () => {
  const samples = [
    [2639, 'D0', '#42647C'], [2640, 'D-6', '#557b92'],
    [3143, 'D-6', '#557b92'], [3144, 'D-5', '#c8b99a'],
    [3335, 'D-5', '#c8b99a'], [3336, 'D-4', '#6b7071'],
    [5759, 'D-4', '#6b7071'], [5760, 'D-3', '#607b83'],
    [7439, 'D-3', '#607b83'], [7440, 'D-1/unresolved', '#42647C'],
    [10919, 'D0', '#42647C'], [10920, 'D+1', '#c8b99a'],
    [12239, 'D+1', '#c8b99a'], [12240, 'D+2', '#354f65'],
    [12959, 'D+2', '#354f65'],
  ];
  for (const [frame, day, shirt] of samples) {
    assert.equal(wardrobeAtFrame('DAMAR', frame).day, day, `frame ${frame}`);
    assert.equal(wardrobeAtFrame('DAMAR', frame).shirt.toLowerCase(), shirt.toLowerCase(), `frame ${frame}`);
  }
  assert.equal(wardrobeAtFrame('RIAN', 4000).shirt, '#65866a');
  assert.match(renderFrameSvg(2800), /#557b92/);
  assert.match(renderFrameSvg(3250), /#c8b99a/);
  assert.match(renderFrameSvg(5800), /#607b83/);
  assert.match(renderFrameSvg(11300), /#c8b99a/);
  assert.match(renderFrameSvg(12400), /#354f65/);
});

test('uses only measured half-open phoneme intervals for mouth visemes', () => {
  assert.equal(visemeAtFrame(102, null), 'REST');
  const cue = { phonemes: [
    { start_sample: 204999, end_sample: 205000, phoneme: 'a' },
    { start_sample: 205000, end_sample: 205001, phoneme: 'm' },
  ] };
  assert.equal(visemeAtFrame(102, cue), 'MBP');
  assert.equal(visemeAtFrame(102, { phonemes: [{ start_sample: 205001, end_sample: 205100, phoneme: 'a' }] }), 'REST');
});

test('keeps Damar’s watch on his anatomical left wrist', () => {
  for (const frame of [1200, 4500, 5760, 12400]) {
    const svg = renderFrameSvg(frame);
    assert.match(svg, /data-prop="wrist-watch" data-side="anatomical-left"><rect x="106"/);
    assert.equal((svg.match(/data-prop="wrist-watch"/g) ?? []).length, 1);
  }
});

test('keeps the watch insert readable after the gate closeup', () => {
  const gate = renderFrameSvg(320);
  const insert = renderFrameSvg(350);
  assert.match(gate, /M0 592 H1920 M0 663 H1920/);
  assert.match(insert, /data-prop="left-wrist-watch-insert" data-owner="DAMAR"/);
  assert.doesNotMatch(insert, /M0 592 H1920 M0 663 H1920/);
});

test('SC01 uses one continuous off-screen owner narration and disables legacy speech', () => {
  assert.equal(resolveFrame(100).cue?.speaker, 'Rian VO');
  assert.equal(resolveFrame(500).cue?.speaker, 'Rian VO');
  assert.equal(resolveFrame(1079).cue, null);
  assert.equal(timeline.audio.scene_overrides.SC01.source_file, 'production/EP001/audio/owner-uploads/Sonna_Simon.mp3');
  assert.deepEqual(timeline.sequences[1], { id: 2, title: 'Tujuh hari sebelumnya', start_frame: 1080, end_frame: 2640 });
  for (const frame of [100, 280, 460, 650, 850, 970]) {
    const svg = renderFrameSvg(frame);
    assert.doesNotMatch(svg, /data-viseme=/, `frame ${frame} does not animate a legacy mouth track`);
  }
});

test('SC01 stages the RT knock at a door with Rian’s avoidance separated in frame', () => {
  const state = resolveFrame(456);
  const svg = renderFrameSvg(456);
  assert.equal(state.shot.visual_2d.backdrop_override, 'GOSSIP_DOOR');
  assert.match(svg, /data-set="gossip-door-backdrop"/);
  assert.match(svg, /data-gesture="door-knock"/);
  assert.match(svg, /data-actor="RIAN"[^>]*transform="translate\(1420\.00/);
  assert.match(svg, /data-actor="RT"[^>]*transform="translate\(800\.00/);
  assert.doesNotMatch(svg, /data-depth="foreground"[^>]*>[\s\S]*?M0 592 H1920/);
});

test('keeps Rian in sandals and limits the mismatched pair to D0', () => {
  for (const [frame, style] of [[587, 'mismatched-sandals'], [6719, 'sandals'], [9359, 'mismatched-sandals'], [12017, 'sandals'], [12683, 'sandals']]) {
    const svg = renderFrameSvg(frame);
    assert.match(svg, new RegExp(`data-prop="footwear" data-actor="RIAN" data-style="${style}"`), `frame ${frame}`);
  }
});

test('keeps the torso connected through the waist without the old deep cutout', () => {
  const frame = renderFrameSvg(1632);
  assert.match(frame, /q-70 18 -142 0Z/);
  assert.doesNotMatch(frame, /q-70 -183 -142 0Z/);
});

test('does not add a gesture to speech and releases explicit offers before prop contact', () => {
  assert.equal(gestureForActor('Joko looks toward truck, then speaks.', 'JOKO', 1, 520), false);
  const staging = 'Rian offers help; prepare F12024, four grips F12036, lift F12048.';
  assert.equal(gestureForActor(staging, 'RIAN', 2, 12000), true);
  assert.equal(gestureForActor(staging, 'DAMAR', 2, 12000), false);
  assert.equal(gestureForActor(staging, 'RIAN', 2, 12030), false);
});

test('keys table lift and carry to the authored SH073 event frames', () => {
  const staging = timeline.subshots.find((shot) => shot.id === 'SH073.01').visual_2d.staging;
  assert.deepEqual(stagingEvents(staging).map((event) => event.frame), [11928, 12024, 12036, 12048, 12066, 12072]);
  assert.match(renderFrameSvg(12047), /data-prop="event-table" transform="translate\(1020 850\)"/);
  assert.match(renderFrameSvg(12066), /data-prop="event-table" transform="translate\(1020 824\)"/);
  assert.match(renderFrameSvg(12107), /data-prop="event-table" transform="translate\(1020 752\)"/);
  assert.doesNotMatch(renderFrameSvg(12035), /data-contact="event-table-four-grip"/);
  const gripped = renderFrameSvg(12036);
  assert.equal((gripped.match(/data-hand="(?:DAMAR|RIAN)-(?:left|right)"/g) ?? []).length, 4);
  assert.match(gripped, /data-grip-end="left" data-grip-x="700"/);
  assert.match(gripped, /data-grip-end="left" data-grip-x="724"/);
  assert.match(gripped, /data-grip-end="right" data-grip-x="1316"/);
  assert.match(gripped, /data-grip-end="right" data-grip-x="1340"/);
  const actorX = (actor) => Number(gripped.match(new RegExp(`data-actor="${actor}" data-pose="standing" transform="translate\\(([^ ]+) `))[1]);
  assert.ok(actorX('DAMAR') >= 500 && actorX('DAMAR') <= 550);
  assert.ok(actorX('RIAN') >= 1500 && actorX('RIAN') <= 1550);
  assert.equal((renderFrameSvg(12107).match(/data-hand="(?:DAMAR|RIAN)-(?:left|right)"/g) ?? []).length, 4);
  const actorY = (frame, actor) => Number(renderFrameSvg(frame).match(new RegExp(`data-actor="${actor}" data-pose="[^"]+" transform="translate\\([^ ]+ ([^ )]+)\\)`))[1]);
  assert.ok(Math.abs((actorY(12107, 'DAMAR') - actorY(12071, 'DAMAR')) + 72) < 3);
  assert.ok(Math.abs((actorY(12107, 'RIAN') - actorY(12071, 'RIAN')) + 72) < 3);
});

test('keeps the suitcase planted until grip and lifts it on SH020 authored frames', () => {
  assert.match(renderFrameSvg(3287), /data-prop="suitcase" transform="translate\(1100 865\)"/);
  assert.match(renderFrameSvg(3288), /data-prop="suitcase" transform="translate\(1100 865\)"/);
  assert.match(renderFrameSvg(3297), /data-prop="suitcase" transform="translate\(1100 848\)"/);
  assert.match(renderFrameSvg(3306), /data-prop="suitcase" transform="translate\(1100 831\)"/);
});

test('uses authored planar sedan front, rear, trunk and door states for their matching plates', () => {
  assert.match(renderFrameSvg(7560), /data-prop="sedan-front"/);
  assert.match(renderFrameSvg(7608), /data-prop="sedan-rear" data-trunk="closed"/);
  assert.match(renderFrameSvg(3144), /data-prop="sedan-trunk" data-trunk="open"/);
  assert.match(renderFrameSvg(7656), /data-door-state="closed"/);
  assert.match(renderFrameSvg(7704), /data-door-state="intermediate"/);
  assert.match(renderFrameSvg(7740), /data-door-state="open"/);
});

test('frames the SH001 towing wheel as a wheel-and-empty-bed insert', () => {
  const start = renderFrameSvg(0);
  const end = renderFrameSvg(47);
  assert.match(start, /data-prop="tow-wheel-insert" data-distance-px="0\.00"/);
  assert.match(start, /data-prop="road-texture" transform="translate\(0\.00 0\)"/);
  assert.match(start, /data-prop="tow-wheel" transform="rotate\(0\.0 -180 -6\)"/);
  assert.match(end, /data-distance-px="560\.00"/);
  assert.match(end, /data-prop="road-texture" transform="translate\(-560\.00 0\)"/);
  assert.match(end, /data-prop="tow-wheel" transform="rotate\(182\.3 -180 -6\)"/);
  assert.match(start, /r="176"/);
  assert.doesNotMatch(start, /data-prop="sedan"/);
});

test('supports and secures the loaded sedan, then drives the tow truck out east', () => {
  const loaded = renderFrameSvg(10535);
  assert.match(loaded, /data-prop="tow-truck" data-center-x="1120"/);
  assert.match(loaded, /data-prop="tow-bed-sedan" data-deck-supported="true" data-center-x="1015" data-center-y="753"/);
  assert.equal((loaded.match(/data-prop="sedan-tie-downs"/g) ?? []).length, 1);
  assert.equal((loaded.match(/stroke="#b79d67" stroke-width="8"/g) ?? []).length, 1, 'both wheel straps are visible');

  const departureStart = renderFrameSvg(10800);
  const departureEnd = renderFrameSvg(10919);
  assert.match(departureStart, /data-prop="tow-truck" data-center-x="1120"/);
  assert.match(departureEnd, /data-prop="tow-truck" data-center-x="2570"/);
  assert.match(departureEnd, /data-prop="tow-bed-sedan" data-deck-supported="true" data-center-x="2465"/);
});

test('gives the four rumor speakers their distinct authored gate, terrace, street and doorway locations', () => {
  const frames = [8256, 8352, 8448, 8544];
  const expected = ['gossip-gate-backdrop', 'gossip-terrace-backdrop', 'gossip-street-backdrop', 'gossip-door-backdrop'];
  const rendered = frames.map(renderFrameSvg);
  for (let index = 0; index < rendered.length; index += 1) assert.match(rendered[index], new RegExp(`data-set="${expected[index]}"`));
  assert.equal(new Set(expected.filter((id) => rendered.some((svg) => svg.includes(`data-set="${id}"`)))).size, 4);
});

test('shows the inspector camera and keeps sedan inspection actors beside the car', () => {
  for (const frame of [7584, 7632]) {
    const svg = renderFrameSvg(frame);
    assert.match(svg, /data-set="inspector-photograph-pose"/);
    assert.match(svg, /data-prop="inspection-camera"/);
    assert.match(svg, /data-actor="INSPECTOR"[^>]*transform="translate\(1470/);
  }
  const permission = renderFrameSvg(7716);
  assert.match(permission, /data-actor="DAMAR"[^>]*transform="translate\(1470/);
});

test('shows residents carrying chairs and lowers each chair to floor contact before release', () => {
  const carry = renderFrameSvg(11832);
  assert.equal((carry.match(/data-prop="resident-chair"/g) ?? []).length, 2);
  assert.equal((carry.match(/data-contact="chair-grip"/g) ?? []).length, 2);
  assert.equal((carry.match(/data-state="carried"/g) ?? []).length, 2);
  const carriedFoot = Number(carry.match(/data-carrier="WARGA01" data-state="carried" data-foot-y="([\d.]+)"/)[1]);
  assert.ok(carriedFoot < 890 && carriedFoot > 875, `carried chair should clear the ground: ${carriedFoot}`);

  const lowering = renderFrameSvg(11904);
  assert.equal((lowering.match(/data-state="lowering"/g) ?? []).length, 2);
  assert.match(lowering, /data-carrier="WARGA01" data-state="lowering" data-foot-y="\d+\.\d"/);
  const grounded = renderFrameSvg(11927);
  assert.equal((grounded.match(/data-state="grounded"/g) ?? []).length, 2);
  assert.match(grounded, /data-carrier="WARGA02" data-state="grounded" data-foot-y="990\.0"/);
});

test('builds four six-chair event rows with a clear center carry aisle', () => {
  const event = renderFrameSvg(10968);
  assert.equal((event.match(/data-prop="event-chair"/g) ?? []).length, 24);
  for (let row = 1; row <= 4; row += 1) {
    assert.equal((event.match(new RegExp(`data-prop="event-chair" data-row="${row}"`, 'g')) ?? []).length, 6);
  }
  assert.match(event, /data-set="center-aisle" data-clear-width="330"/);
  assert.match(event, /data-prop="event-sound-system"/);
  assert.match(event, /data-prop="speaker-cable" data-route="east-perimeter" d="M1660 670C1712 704 1744 758 1752 820V940"/);
  assert.deepEqual([...event.matchAll(/data-row="([1-4])" data-column="1" data-row-y="(\d+)"/g)].map((match) => Number(match[2])), [548, 616, 684, 752]);
  assert.deepEqual([...event.matchAll(/data-row="([1-4])" data-column="1" data-row-y="\d+" data-foot-y="([\d.]+)"/g)].map((match) => Number(match[2])), [580.5, 653.5, 726.5, 799.5]);
  assert.equal((event.match(/<ellipse cx="0" cy="130"/g) ?? []).length, 24, 'every chair has a visible ground contact shadow');
  assert.equal((event.match(/data-prop="resident-chair"/g) ?? []).length, 0, 'action chairs enter only in SH072');
});

test('animates the S04 wall fan as a restrained planar environment detail', () => {
  const still = renderFrameSvg(4080);
  const next = renderFrameSvg(4081);
  assert.match(still, /data-set="interior-wall-fan"/);
  assert.match(still, /data-motion="fan-blades" transform="rotate\(0\.0\)"/);
  assert.match(next, /data-motion="fan-blades" transform="rotate\(7\.0\)"/);
});

test('shows cash handoff for shared orders and one cup for SH036 own payment', () => {
  const sharedStart = renderFrameSvg(1752);
  const sharedEnd = renderFrameSvg(1818);
  const ownStart = renderFrameSvg(6648);
  assert.match(sharedStart, /data-set="warung-payment-insert"/);
  assert.match(sharedStart, /data-prop="payment-cash" data-bill-count="3" data-owner="DAMAR"/);
  assert.match(sharedEnd, /data-prop="payment-cash" data-bill-count="3" data-owner="JOKO"/);
  assert.match(ownStart, /data-prop="payment-cash" data-bill-count="1" data-owner="DAMAR"/);
  assert.match(ownStart, /data-prop="single-coffee-cup"/);
  assert.doesNotMatch(sharedStart + ownStart, /Rp\s?\d|data-prop="bank-phone"/);
});

test('transfers one key only after receiver grip and completes at release', () => {
  assert.match(renderFrameSvg(9953), /data-prop="key" transform="translate\(1090\.00 714\)/);
  assert.match(renderFrameSvg(9954), /data-prop="key" transform="translate\(1090\.00 714\)/);
  assert.match(renderFrameSvg(9957), /data-prop="key" transform="translate\(1106\.00 714\)/);
  assert.match(renderFrameSvg(9960), /data-prop="key" transform="translate\(1122\.00 714\)/);
  assert.equal((renderFrameSvg(9957).match(/data-prop="key"/g) ?? []).length, 1);
});

test('shows the specified fictional bank amount and confirmation state at authored frames', () => {
  const ready = renderFrameSvg(3707);
  const processing = renderFrameSvg(3708);
  const success = renderFrameSvg(3732);
  assert.match(ready, /data-prop="bank-phone" data-screen-state="ready"/);
  assert.match(ready, /Rp750\.000/);
  assert.match(ready, />Konfirmasi</);
  assert.match(processing, /data-screen-state="processing"/);
  assert.match(processing, />Memproses</);
  assert.match(success, /data-screen-state="success"/);
  assert.match(success, />Berhasil</);
  assert.match(success, /Rp750\.000/);
});

test('uses screenplay text for group rumor and correction send timing', () => {
  const beforeRumor = renderFrameSvg(8663);
  const rumor = renderFrameSvg(8664);
  const beforeDraft = renderFrameSvg(8783);
  const draft = renderFrameSvg(8784);
  const beforeSend = renderFrameSvg(8855);
  const sent = renderFrameSvg(8856);
  assert.match(beforeRumor, /data-screen-state="group-open"/);
  assert.match(rumor, /data-screen-state="rumor-visible"/);
  assert.match(rumor, />Serius\? Pak Damar</);
  assert.match(rumor, />bangkrut\?</);
  assert.doesNotMatch(beforeDraft, /data-message="rian-correction"/);
  assert.match(draft, /data-screen-state="correction-draft"/);
  assert.match(draft, />Saya cuma lihat</);
  assert.match(beforeSend, /data-screen-state="correction-draft"/);
  assert.match(sent, /data-screen-state="correction-sent"/);
});

test('shows Nisa receipt as paid once with no invented amount or identity', () => {
  const frame = renderFrameSvg(10584);
  assert.match(frame, /data-prop="tuition-phone" data-screen-state="paid"/);
  assert.match(frame, />Pendaftaran</);
  assert.match(frame, />LUNAS</);
  assert.equal((frame.match(/data-prop="tuition-phone"/g) ?? []).length, 1);
  assert.doesNotMatch(frame, /Rp[0-9]|Nisa|nomor rekening/i);
});

test('keeps every explicit staging event inside its authored half-open subshot', () => {
  let count = 0;
  for (const shot of timeline.subshots) {
    for (const event of stagingEvents(shot.visual_2d.staging)) {
      assert.ok(event.frame >= shot.start_frame && event.frame < shot.end_frame,
        `${shot.id} event ${event.label} F${event.frame} falls outside [${shot.start_frame}, ${shot.end_frame})`);
      count += 1;
    }
  }
  assert.ok(count > 0);
});

test('keeps Damar on the moving motorcycle, exits the morning ride, and cuts to two parked arrivals', () => {
  const state = (frame) => {
    const svg = renderFrameSvg(frame);
    const x = Number(svg.match(/data-prop="motorcycle" data-center-x="([-\d.]+)"/)[1]);
    const degrees = Number(svg.match(/rotate\(([-\d.]+) -112 -18\)/)[1]);
    const riding = /data-prop="motorcycle-rider" data-actor="DAMAR"/.test(svg);
    const standingDamar = /data-actor="DAMAR" data-pose=/.test(svg);
    return { x, degrees, riding, standingDamar };
  };
  assert.ok(Math.abs(wheelAngleFromDistance(49) - 57.2957795) < 1e-5);
  assert.deepEqual(state(5856), { x: 1025, degrees: 0, riding: true, standingDamar: false });
  assert.ok(state(5928).x > 1600);
  assert.ok(state(5928).degrees > 0);
  assert.ok(state(5999).x > 2250, 'SH032 departure clears the right edge');
  assert.deepEqual(state(6000), { x: -450, degrees: 0, riding: true, standingDamar: false });
  assert.ok(state(6036).x < 400, 'the arriving motor stays clear of Joko at his counter');
  assert.equal(state(6071).riding, true);
  assert.equal(state(6072).riding, false);
  assert.equal(state(6072).standingDamar, true);
  assert.equal(state(6072).x, 1025);
  assert.match(renderFrameSvg(6072), /data-prop="helmet" data-state="placed"/);
  assert.deepEqual(state(6073), state(6072));
  assert.equal(state(12287).riding, true);
  assert.equal(state(12287).standingDamar, false);
  assert.ok(state(12264).x < 400, 'the second arriving motor stays clear of Joko at his counter');
  assert.equal(state(12288).riding, false);
  assert.equal(state(12288).standingDamar, true);
  assert.match(renderFrameSvg(12288), /data-prop="helmet" data-state="placed"/);
  assert.equal(state(12287).x, state(12288).x);
});

test('shows Damar holding the helmet before the riding cut', () => {
  const prep = renderFrameSvg(5808);
  const ride = renderFrameSvg(5856);
  assert.match(prep, /data-set="open-carport-gate"/);
  assert.match(ride, /data-set="open-carport-gate"/);
  assert.doesNotMatch(prep, /<path d="M0 592 H1920 M0 663 H1920"/);
  assert.match(prep, /data-prop="helmet" data-state="held" data-owner="DAMAR"/);
  assert.doesNotMatch(prep, /data-prop="motorcycle-rider"/);
  assert.match(renderFrameSvg(5824), /data-prop="helmet" data-state="donning"/);
  assert.match(renderFrameSvg(5824), /data-contact="helmet-grip" data-owner="DAMAR"/);
  assert.match(renderFrameSvg(5855), /data-prop="helmet" data-state="worn"/);
  assert.doesNotMatch(renderFrameSvg(5855), /data-contact="helmet-grip"/);
  assert.match(ride, /data-prop="motorcycle-rider" data-actor="DAMAR"/);
  assert.doesNotMatch(ride, /data-prop="helmet" data-state="held"/);
});
