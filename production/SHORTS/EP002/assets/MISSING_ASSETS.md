# EP002 remaining asset queue

> This queue is for the earlier full-3D prototype. It is superseded as a production checklist by `CINEMATIC_ENGINE_AUDIT.md`, which records the current pure-2.5D pivot and missing episode package inputs.

The detailed inventory and current status are authoritative in `asset-registry.json`. Current counts: 128 CREATE, 1 MODIFY, 2 REUSE, 1 DOWNLOADED and 6 BLOCKED.

## Blocked

1. **Face controls and expression shapes (A017):** build and validate eye, brow, mouth and jaw controls or shape keys on all four characters.
2. **Daylight and interior HDRI (A124–A125):** no HDRI files are included; the scene currently uses a procedural world.
3. **Home ambience (A126), street ambience (A128), phone alert (A138):** no verified local file is available. Do not mark them delivered until the file itself is saved and validated.

## Modify

1. **Hand rig and grasp poses (A016):** add finger articulation and controls for holding the phone, packaging, cookware, plates and transaction props.

## Polish and inspect before production use

1. Review each story prop close up: money, packaging, tape, bubble wrap, egg separator, window-gap brush, soap bottle, phone, kitchen tools and warung stock.
2. Audit scale, origins/pivots and dimensions for each reusable object. Add bevels, seams, labels, roughness variation and edge wear where shots need them.
3. Improve shoulder, hip and hand contact deformation; refine action timing, hand contact and secondary motion per character.
4. Review each room/environment set dressing against the Indonesian domestic and neighborhood setting, including the roof, drainage, utility wires, stall frontage and neighboring houses.
5. Listen to every locally generated audio file in context and adjust gain/timing; the current checks validate decoding and levels, not subjective sound quality.

Animation actions exist in the GLB, but do not assume they are final shot-ready performance. No EP002 video production has started.
