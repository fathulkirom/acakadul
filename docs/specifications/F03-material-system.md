# F03 — Procedural Material System
Status: research-backed design draft; implementation HOLD.
## Evidence and decision
Blender Principled BSDF uses OpenPBR layers: https://docs.blender.org/manual/en/5.0/render/shader_nodes/shader/principled.html . Use shared Principled graphs rather than renderer-specific toon graphs; roughness controls highlight spread, metallic distinguishes bare metal from dielectric, sheen for cloth, coat for lacquer. EEVEE and Cycles differ: https://docs.blender.org/manual/en/5.0/render/eevee/material_settings.html and https://docs.blender.org/manual/en/5.0/render/shader_nodes/output/material.html . Explicit thickness for thin leaves where applicable. Exact Blender release and socket mapping must be pinned/tested before implementation.
## Contract
MaterialSpec: id, version, family, base_color_srgb, roughness, metallic, ior, seed, texture_scale_m, variation_strength, bump_distance_m, bump_strength, wear, moisture, detail_profile, source_license. Validate finite numeric values, positive scale, bounded weights [0,1], unique id/version. Convert sRGB to linear using c/12.92 if c<=0.04045 else ((c+0.055)/1.055)^2.4. Data maps remain non-color. Canonical spec hash caches reusable node groups; instance variation uses stable seeded attributes, not frame randomness.
## Algorithm
Stable rest/object-local coordinates in meters -> scale by inverse feature size -> seeded low-frequency noise -> interpolate palette in linear space -> bounded roughness variation -> optional fine bump -> Principled -> Material Output. For deforming meshes use stable UV/rest coordinates; never world noise on moving characters. Keep silhouette geometry separate from bump. Wear mask from authored semantic attributes (contact, exposed edge, dirt) multiplied by bounded noise; no random dirt everywhere. Wetness reduces roughness and darkens selected dielectric surfaces; no blanket metallic conversion.
## Initial recipes (artistic hypotheses, not measured)
Family | roughness | metallic | feature size m | optional treatment
Wood | .55-.85 | 0 | .02-.10 | directional grain, local axis aligned, bump .0005-.001
Concrete | .75-.95 | 0 | .03-.15 | mottling, bump .0005-.002
Cloth | .70-.95 | 0 | .005-.02 | restrained sheen, no fine weave at distance
Skin | .45-.70 | 0 | .03-.10 | subtle hue variation, no pore detail, optional SSS hero only
Plastic | .30-.65 | 0 | .05-.20 | minimal variation
Bare metal | .25-.65 | 1 | .02-.10 | directional roughness variation
Painted metal | .35-.70 | 0 | .02-.10 | exposed-metal mask only at chips
Ceramic | .20-.55 | 0 | .05-.20 | optional glaze
Soil | .80-1 | 0 | .03-.20 | broad color variation
Leaves | .55-.85 | 0 | .02-.08 | optional translucency/thickness hero
## Detail profiles
Background: palette + constant roughness; medium: one broad noise and optional roughness modulation; hero: broad noise + fine bump + justified extra lobe. Avoid displacement and transparency by default. Profile selection by projected size and story importance; benchmark before hard limits. Share materials and node groups; do not create per-object copies unnecessarily.
## Tests and acceptance
Unit: schema rejects invalid ranges; sRGB conversion black/white and 0.5 -> ~0.214041; deterministic graph and seed; material cache invalidation; valid socket names and graph connections; no missing external assets.
Visual fixture: chair, concrete wall, cotton shirt, skin bust, painted/bare metal, cup, soil and leaf. Neutral, warm and cool light; fixed exposure, camera and color management. Render all profiles, compare EEVEE and selected Cycles references. Animated camera and moving/deforming object 48 frames: no visible swimming, flicker, moire, unintended seams, excessive gloss or loss of identity. Review material separation and style; no AI-generated textures.
Performance: record warm/cold shader compilation, median/p95 frame time, peak RAM/VRAM on Windows GTX 1660 Super, identical scene settings. Compare against constant-material baseline. Budget and tolerances approved from measured pilot; no unsupported performance claims. F02 anchors/geometry and F01 palette are dependencies. HOLD until version, fixture and execution package approved.
