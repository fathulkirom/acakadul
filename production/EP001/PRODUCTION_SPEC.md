# EP001 — Production specification
DRAFT / HOLD. Owner approval required before execution. SCREENPLAY.md, SHOT_LIST.md, TIMELINE.json are provisional. Kursi di Teras pilot superseded. Film only, not an application. F00–F26 reference only; no database, scheduler, generic engine, Remotion, GUI or F27–F29. OpenCode executes approved visual/audio specifications, not creative redesign. No paid services or AI image/video generators. No main merge.

## Art and assets
Original Indonesian everyday-life social satire, cinematic organic low-poly, human proportions, no stickmen/slideshow. Damar 43 neat polo/watch, generous and recognition-seeking; Ratih 40 maroon hijab candidate, practical; Rian 27 green casual shirt, shorts/sandals, narrator and participant; Joko 52 coffee seller, deadpan; RT practical; Nisa college student, considerate; supporting neighbors, inspector and towing worker. Reuse rigs with distinct silhouettes and wardrobe. Fictional gang, carport, warung, dining room, event area. Props: sedan, old motor, helmet, keys, towing flatbed, ladder, luggage, smartphone with fictional screen, notebook, invoice, coffee glasses, money, tools, furniture, clock, fan, dispenser, event tent, chairs, speakers, cables, decorations.
World meters Z up. Warung candidate 4.5x3.5m roof 2.8m, table 2.4x.65m height .75m, bench .45m. Dining 4x3.5m ceiling 2.8m, table 1.4x.8m height .75m, door .8x2.1m. Gang width revised candidate 5.5m, carport 3.5x6m, sedan 4.6x1.8x1.5m, towing 7.5x2.3x2.6m bed 5.2x2.2m. Validate swept path and actual loading space. Event tent 5x6m, 24 instanced chairs, table 1.6x.7m, two speakers; place without blocking necessary access. Dimensions not locked.

## Visual direction
S01 hook and S06–07 return share exact world state, wardrobe, sandals, vehicle positions, sun and ambience. S02/05/09 reuse warung framing for contrast. S03 day variation via wardrobe and lighting: morning 30deg, midday 65deg, afternoon 18deg artistic elevations. S04 dining night, 3000K practical key, 6500K window fill, approximate 3:1, no narrator or music; keep faces readable. S05 motor wheel angle distance/radius, planted feet and stand contact, staggered reaction. S06 graphic match montage SH045–048 50mm, eyes around 40% frame, 96 frames each, no leasing uniform, fictional group clarification; J-cut truck sound. S07 use marked time ellipsis for loading, no full mechanical simulation; single authority key handoff; calm reflection. S08 warm afternoon 25deg candidate, 4500K key, shared table controller with four grip anchors and IK, varied background actions, no crowd simulation. S09 35mm fixed focal length dolly back 2.4m over 3s, height 1.55m candidate, fade final 24 frames. All camera and lighting values provisional. Preserve screen axis, eyelines, identity and contact.

## Audio and delivery
Indonesian natural dialogue, separate narrator, dialogue, ambience, foley, music stems. Narrator has no lip sync. Actual recorded or licensed approved voice first; measure sample durations and align phonemes before final timing. No forced time stretch or truncation. Foley follows contact, vehicle sounds consistent; music sparse, original/licensed, no paid synthesis without approval. S03 ladder, cloth, luggage, paper, phone; S04 clock/fan/chair/book; S05 motor/stand/glass/pen; S06 photo/group/vehicle; S07 key and engine, soft motif from 07:06; S08 furniture and tent, motif from 08:12; S09 laughter and ambience, music after last dialogue. Candidate mix -16 LUFS +/-1, <=-1 dBTP, not platform mandate.
Windows GTX1660 Super 6GB, RAM16GB. Blender/Python/FFmpeg, Eevee primary, AgX, 1920x1080 16:9 24fps, 48kHz stereo. Target 12960 frames, 25,920,000 samples/channel. 480p blocking, 720p preview, representative 1080p benchmark before full render. Numbered image sequence, resume missing frames, approved H264 MP4 and subtitles. Keep large outputs outside Git. No benchmark yet.

## Blockers and review gates
1. Continuity revision 01 authored in SCREENPLAY.md story clock; verify with owner and animatic. Friday tuition deadline and sale, Saturday event, shared RT balance, helmet, coffee ellipsis, short group clarification and towing ellipsis now specified. Not yet visually tested.
2. Narrative revision 02: shorten dense lines, open with towing sound and detail in first two seconds, keep visual irony and natural speech; avoid repeating visible actions. Read through and measure actual audio; revise pauses and subshots. All timestamps and beats remain targets.
3. Lock character designs, dimensions, coordinate layout, vehicle clearance, camera subshots, contact and sound cues.
4. Owner approves creative lock and voice. Then authorized asset/blocking work and animatic; validate story, motion, lip sync, contacts, continuity, no clipping, render time/RAM/VRAM. No claim of pass without evidence.
5. Owner approves render. No generic application development. Commit only useful production source/specifications and small evidence manifests.

## Camera revision 03
81 editorial blocks expanded into 134 provisional camera subshots in SHOT_LIST.md and TIMELINE.json. Lens, cut range, movement and axis group defined; exact world transforms pending environment layout and blocking. Validate eyelines, safe camera clearance, truck continuity, dialogue coverage and contact visibility in animatic. No full render authorization.

## Character and acting revision 04 — candidate designs
| ID | Age | Height m | Silhouette | Wardrobe | Acting signature |
|---|---:|---:|---|---|---|
| DAMAR | 43 | 1.72 | broad shoulders, slight belly, short side-part black hair | navy polo #42647C, charcoal trousers #383D43, watch left wrist | measured steps, open palm, polite smile; S04 gaze drops; S07 relaxed shoulders |
| RATIH | 40 | 1.58 | upright, oval face, fitted cloth hijab silhouette | maroon hijab #783E4D, cream tunic #D7C7AC, dark trousers | small deliberate gestures, direct gaze, no exaggerated anger |
| RIAN | 27 | 1.69 | slim, short uneven hair, relaxed shoulders | green tee #65866A, charcoal shorts #525B60, sandals | quick gaze shifts, slight forward lean, hesitant apology, comic delayed reaction |
| JOKO | 52 | 1.65 | stocky, lowered shoulders, receding hair | brown tee #80634F, dark apron #444B4B | economical movement, deadpan pauses, pen and cup handling |
| RT | 48 | 1.68 | upright, slight belly, neat short hair | cream shirt #C8B99A, dark trousers | notebook held close, habitual request gesture, brief surprise then nod |
| NISA | 18 | 1.6 | slim, natural upright posture, shoulder-length dark hair | pastel blouse #A9B9C6, dark trousers | quiet gestures, restrained worry, small relieved smile |
Use original connected organic low-poly meshes; adult proportions roughly 6.5–7 heads, differentiated shoulder/hip widths and facial silhouette, separate clothing, hands with articulated fingers, eyelids and brows. Hero body/head/hands candidate 5k–25k triangles excluding clothes; supporting 2k–10k; benchmark before lock. Rig root/pelvis/spine/neck/head, clavicles, arms, legs, feet/toes, fingers, eye/jaw controls; IK feet/hands, FK free gestures; normalize weights. Face shape keys for blink L/R, brow raise/lower, smile, lip press, open/spread/round, jaw and cheek; Indonesian visemes aligned to actual audio, narrator no lip sync. No automatic random facial motion during emotional beats. Wardrobe continuity: D0 S01/S06 final/S07 Damar navy polo; D-6 blue, D-5 cream, D-4 gray, S04 same gray; S05 muted blue; S08 cream; S09 navy variant. Rian mismatched sandals D0 only, match S01/S07. Damar watch left wrist throughout. Background residents original variants, no identical clones in foreground. Inspector and towing worker distinct; no real company branding.
Walk starting targets Damar 1.1m/s, Rian 1.3, Ratih .95, Joko .85, RT 1.1, Nisa 1.05; adapt to measured path and shot duration rather than slide feet. Stance around 60%, planted feet world-space, opposite arm swing, pelvis weight transfer. Contact tolerance provisional 1cm feet/hands, hand orientation 5deg; review at normal speed and close-up. No full-body idle loop over intentional acting. Reaction begins after stimulus, candidate 4–12 frames; blink 3–6 frames when motivated. Keep gestures within actual reach; prop authority single object, atomic handoff. Test front/side/three-quarter silhouette, walk, sit, grip, facial expressions, wardrobe deformation, and 48-frame representative render after approval. All designs and numeric targets provisional; no mesh or animation exists yet.

## Environment revision 05 — provisional layout
World bounds X [-24,24], Y [-18,18], Z up, road along X, north +Y. Area rectangles below use southwest corner and width/depth in meters. House interior dining room 4x3.5m within house; door opens into clear space. Carport joins road at Y=2.75; provide pedestrian access from house. Warung faces north toward road. Event area south of road, no tent poles in road. All layout coordinates candidate, not measured render geometry.
| Area | X | Y | Width | Depth |
|---|---:|---:|---:|---:|
| WORLD | -24 | -18 | 48 | 36 |
| ROAD | -24 | -2.75 | 48 | 5.5 |
| DAMAR_HOUSE | -14 | 7 | 8 | 10 |
| CARPORT | -6 | 2.75 | 3.5 | 6 |
| WARUNG | -13 | -7 | 4.5 | 3.5 |
| RIAN_HOUSE | -6 | -13 | 6 | 9 |
| EVENT | 7 | -13 | 8 | 9 |
| NEIGHBOR | 7 | 5 | 8 | 10 |
| Prop | X m | Y m | Z m | Interaction |
|---|---:|---:|---:|---|
| SEDAN | 4.6 | 1.8 | 1.5 | wheel pivots, doors, trunk, key |
| TOWING | 7.5 | 2.3 | 2.6 | secured sedan state; loading offscreen |
| MOTOR | 1.95 | 0.75 | 1.1 | wheel, steering, stand, helmet |
| WARUNG_TABLE | 2.4 | 0.65 | 0.75 | cup and cash anchors |
| BENCH | 2.4 | 0.35 | 0.45 | seat anchors |
| DINING_TABLE | 1.4 | 0.8 | 0.75 | ledger and glass anchors |
| EVENT_TABLE | 1.6 | 0.7 | 0.75 | four grip anchors |
| CHAIR | 0.45 | 0.48 | 0.85 | seat and carry anchors; 24 instances |
| TENT | 5 | 6 | 2.8 | static poles, subtle cloth |
| GLASS | 0.075 | 0.075 | 0.11 | base and grip; liquid states |
| LEDGER | 0.21 | 0.15 | 0.025 | page and slide |
| PHONE | 0.075 | 0.008 | 0.15 | grip and fictional screen |
| LADDER | 0.45 | 0.12 | 2.4 | two hand anchors |
| SUITCASE | 0.55 | 0.24 | 0.38 | handle anchor |
Towing enters from west, stops near X=-4 Y=0, departs east. Do not assume 5.5m road sufficient for loading: test swept path, ramp length, approach angle, carport alignment, overhead clearance; use offscreen loading only if plausible, otherwise revise staging. Rian crossing path must be clear and fit actual time. Camera collision proxies for walls and roof; doors and trunk have functional hinges. Ground contact at Z=0; normalized scale, functional pivots, shared materials. Warung props include kettle, sugar jar, glass rack, ledger, cash, worn sign; house includes clock, fan, dispenser, family objects; street includes drains, patched concrete, tropical plants, wires, fences, sandals. Avoid real brands, gratuitous clutter and identical repeated houses. Materials candidate roughness concrete .85, wood .7, fabric .8, painted metal .5, plastic .45; restrained bevel .002–.015m as scale allows. Use mesh instancing for chairs and vegetation, shared meshes for repeated architecture. No new generic environment engine. Validate layout with top-down blocking, camera sightlines, prop reach, walking distance, vehicle clearance and continuity before final coordinates. No actual Blender geometry or benchmark yet.
