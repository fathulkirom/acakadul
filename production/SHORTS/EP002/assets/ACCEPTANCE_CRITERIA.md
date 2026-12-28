# EP002 asset acceptance criteria

Scope: asset preparation and review checkpoints for **3D Cinematic Stickman**. Passing these gates approves an asset candidate for later scene work; it does not approve or start a complete video render.

## 1. Character master and role variants

| Gate | Pass condition | Evidence |
|---|---|---|
| Volumetric 3D | Head, torso, joints, limbs, hands and feet are real mesh volume with depth; no SVG strokes, sprites, billboards or flat character planes | Blender project, GLB reimport and front/side/back renders |
| Shared skeleton | Suami, Istri, Kurir and Penjaga Warung use the same named bone contract, proportions scaled within the role range and reusable animation controls | `stickman-rig-report.json`, `stickman-validation.json` |
| Body rig | Full-body armature includes root, pelvis, spine, head control, articulated hands and feet | Native `.blend` validation |
| IK | Two hand IK chains and two foot IK chains resolve through elbow/knee pole controls; no missing targets | Native `.blend` validation and rendered action poses |
| Gaze/expression | Eye direction can shift, brows and mouth respond to minimal expression controls, and face details remain attached in neutral and lying poses | Per-role face, gaze and expression preview |
| Story interaction | Master rig supports walking, sitting, lying down, holding a phone, carrying a parcel, opening a package and handoff | Shared action preview contact sheet |
| Role readability | Roles remain stickmen and can be recognized by color, proportion or silhouette accents: hair, courier helmet/reflective strips, and shop apron | Per-role contact sheets |
| Ground/contact | Stand, walk and interaction checkpoints show planted foot/prop contact without obvious floating geometry | Rendered pose checkpoints and still integration review |
| Surface quality | Smooth connected joints, no visible holes, severe intersections or disconnected parts in front/side/back/close-up views | Per-role review sheet |

## 2. Character checkpoints

Each role must have a contact sheet with front, side, back, face close-up, expression, gaze and phone-grip views. The shared master also needs visible stand, walk, sit, lie-down, hold-phone, carry-box, open-package, gaze and expression poses. Missing or failed views stay `CREATE_REQUIRED` or `BLOCKED`; they must not be reported as accepted.

## 3. Living-room integration checkpoint

- One stickman is appended to a copy of the existing Indonesian living-room blockout. The source blockout remains unchanged.
- The rendered still shows the full stickman silhouette and readable hand-to-phone contact beside the existing sofa and furniture.
- Camera framing leaves head, feet and key props inside frame. Lighting preserves contact shadows and usable face detail. DOF must not hide the interaction.
- The checkpoint is a single still for asset-fit review. It is not an animatic or video production render.

## 4. Technical and format validation

- Blender 5.3.1 can reopen the master `.blend`; the four role variants share the same skeleton contract and named actions.
- Each mesh is parented to the rig, has an armature modifier and non-empty vertex weights.
- Exported role GLBs reimport in Blender with one armature, the required rig bones, mesh geometry, materials and animation actions.
- Native Blender IK is expected in `.blend`. GLB keeps skeleton and baked animations; Blender IK constraints are not represented by glTF.
- Source scene, scripts and assets retain separate original and normalized/preview outputs.
- Every archived human-character file has a source path, archive path, byte count and SHA-256 in `LEGACY_CHARACTER_ARCHIVE.json`.

## 5. Asset provenance and storage

- Registry records must state source URL, creator, exact license, commercial/modification/redistribution rights, size, checksum, format and validation status where available.
- Free CC0 assets may be redistributed only when the exact source/license evidence supports it. Locally authored assets are identified as project work and follow the repository owner’s redistribution policy.
- Large source packages, renders and models stay in structured local storage. Git receives only manifests, scripts and documentation whose rights are clear.
- Continue checking every EP002 environment, furniture, story prop, material, animation and audio requirement in the registry. Mark absent or unsuitable assets `CREATE_REQUIRED` or `BLOCKED`; do not invent download or license evidence.

## 6. Scope boundaries

- This direction applies only to EP002. EP001 files, rules and active production engine are unchanged.
- The owner-provided original narration remains unchanged.
- No complete EP002 video, final mix, final encode, or publication-readiness claim is part of this asset-preparation stage.
- Owner review is required before locking the character style, acting, prop contacts and integration preview.
