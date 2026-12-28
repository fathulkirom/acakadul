# EP001 3D asset specification
Status: proposed requirements, not acquired assets. Source: SHOT_LIST.md, DIRECTOR_SCRIPT.md, ASSET_MANIFEST.md, MIGRATION_3D.md. EP002 registry compatibility unresolved. All IDs provisional until mapped to shared registry. Reuse compatible licensed assets first.
## Characters
CHR_RIAN: green shirt, charcoal shorts, original identity; shots 03,12,25,26,29,31,32; seated/standing, gaze, confident posture, pay, delayed surprise, embarrassment.
CHR_JOKO: brown shirt/apron; 07,08,14–17,27–28,30,32; economical acting, ledger grip/page turn/write.
CHR_RES_A/B/C: proposed three reusable residents, distinct silhouettes/wardrobe; 04–06,09–11,16,18–24. Assign payment avoidance, conversation, snack return, walk and fake call without adding dialogue.
Rig contract: shared EP002 skeleton if verified; humanoid skin weights, hands/fingers, gaze/blink and expression controls, FK/IK, feet and grip sockets. Neutral pose, documented units/axes, retarget test, seated/walking/contact review. No lip sync required.
## Location
LOC_WARUNG: one connected 3D stage, interior, counter, table, bench, shelf, roof, posts, walls, floor, frontage, alley and neighboring facade/vegetation. Camera coverage for all 32 shots without missing geometry or clipping. Morning lighting; reusable geometry and material variants. Background buildings may be low-detail geometry. Establish consistent floor plane, furniture positions and screen axis.
## Props and shot dependencies
PROP_COFFEE_GLASS + PROP_POUR_VESSEL: 02,13,25–26; liquid level, stable table contact, pour stream and grip.
PROP_CASH: 04,26; handoff state and grip.
PROP_PHONE: 05,23–24; fictional transfer UI, black screen, ear grip.
PROP_LEDGER + PROP_PEN: 14–17,27–28,30,32; hinge/page rig, cover, debt heading, Rian name and gorengan debt revealed independently at verified cues, writing grip. No premature text reveal.
PROP_SNACK + PROP_PLATE: 19–20,30 optional flashback; three-to-one count, hand/plate contact.
PROP_TABLE + PROP_BENCH: group and payment shots; stable furniture geometry and seated contact.
## Materials and technical requirements
PBR base color/roughness/metallic/normal where useful; UVs, consistent scale, no missing textures. Wood, plaster, roof, cloth, skin, glass, paper, food, metal. GLB/glTF candidate interchange, meters/Y-up proposed pending shared engine contract. Texture budget initially 1K props, 2K hero assets, atlases and compression where supported; adjust from measured VRAM and visual tests. Avoid mandatory ray tracing. No AI visual generators.
## Registry and acceptance
For each asset record stable shared ID, path, origin URL or procedural source, license/attribution, checksum, units/axes, rig/material dependencies, shot IDs, reuse/adapt/new decision, status and preview evidence. No download without relevance/license check. Validate geometry, materials, rig deformation, hand/foot contacts, clipping, prop state continuity, portrait framing, and normal-speed motion. First approve warung wide, Joko ledger, Rian reaction and phone insert before full sequence. Preserve original WAV and provisional cues until measured. No production execution before migration gate.
