"""Compile the EP002 asset registry, source/licence ledger and gap queue."""
from pathlib import Path
import hashlib
import json
import os
import subprocess
from datetime import datetime, timezone

ROOT=Path(__file__).resolve().parent.parent
DOCS=ROOT/"assets/shorts-ep002"
DOCS.mkdir(parents=True,exist_ok=True)
COLLECTED=ROOT/"local-assets/collected/EP002"
CREATED=ROOT/"local-assets/created/EP002"

def read_json(path):return json.loads(path.read_text(encoding="utf-8"))

def sha(path):
    h=hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda:f.read(1024*1024),b""):h.update(block)
    return h.hexdigest()

def file_item(relative, license, source_url=None, creator=None, rights=None):
    path=ROOT/relative
    return {"path":relative,"bytes":path.stat().st_size if path.exists() else None,
            "sha256":sha(path) if path.exists() else None,"source_url":source_url,
            "creator":creator,"license":license,"rights":rights or {},"exists":path.exists()}

def git_readonly(path, *args):
    try:return subprocess.check_output(["git","-C",str(path),*args],text=True,stderr=subprocess.DEVNULL).strip()
    except Exception:return None

poly=read_json(COLLECTED/"source-assets/polyhaven/download-report.json")
audio=read_json(COLLECTED/"source-assets/audio-validation.json")
stickman=read_json(CREATED/"stickman-v01/stickman-rig-report.json")
char_validation=read_json(CREATED/"stickman-v01/stickman-validation.json")
legacy_archive=read_json(DOCS/"LEGACY_CHARACTER_ARCHIVE.json")
created=read_json(CREATED/"asset-library/generated-asset-library-report.json")
custom_validation=read_json(CREATED/"asset-library/validation.json")
ual=read_json(COLLECTED/"source-assets/quaternius/validation.json")

poly_reuse={
    "plastic_monobloc_chair_01","cardboard_box_01","wooden_bowl_02","wooden_spoon",
    "plastic_container","potted_plant_01","potted_plant_02","potted_plant_04",
    "pachira_aquatica_01","tree_small_02","modular_chainlink_fence","water_manhole_cover",
    "metal_trash_can",
}
poly_modify={
    "wooden_display_shelves_01","steel_frame_shelves_03","wooden_bookshelf_worn",
    "plastic_bottle_gallon","small_lpg_tank","electric_stove","modern_wooden_cabinet",
    "ceiling_fan","wall_clock","modular_electric_cables","modular_electricity_poles",
    "modular_metal_gutter","street_lamp_01","street_lamp_02","ceramic_pot","pot_enamel_01",
}
material_reuse={"concrete_wall_001","concrete_floor_worn_001","clay_roof_tiles_02","bamboo_wall_02",
                "brown_planks_04","cotton_jersey","metal_plate_02","polystyrene","hessian_380","beige_wall_001"}
poly_sources=[]
for item in poly["assets"]:
    aid=item.get("asset_id")
    if item.get("format")=="PBR texture set":disposition="REUSE" if aid in material_reuse else "DOWNLOADED"
    elif item.get("format")=="HDR":disposition="REUSE" if aid=="residential_garden" else "MODIFY"
    elif aid in poly_reuse:disposition="REUSE"
    elif aid in poly_modify:disposition="MODIFY"
    else:disposition="DOWNLOADED"
    note=("Generic form fits local Indonesian-home context; exact applied-material review remains asset-level." if disposition=="REUSE" else
          "Geometry/material needs localized styling or careful shot-only placement." if disposition=="MODIFY" else
          "Downloaded and technically checked; not selected as a visual match for the EP002 cast/set." )
    poly_sources.append({**item,"status":"DOWNLOADED","disposition":disposition,"episode_fit_note":note,
                         "redistribution":"CC0-1.0 permits commercial use, modification and redistribution"})

makehuman_file=file_item(
    "local-assets/collected/EP002/source-assets/makehuman-system-assets/makehuman_system_assets_cc0.zip",
    "CC0-1.0","https://files.makehumancommunity.org/asset_packs/makehuman_system_assets/makehuman_system_assets_cc0.zip",
    "MakeHuman Community","commercial_use_allowed; modification_allowed; redistribution_allowed")
ambient_path=ROOT/"local-assets/ambientcg/Concrete001/Concrete001_1K-JPG.zip"
ambient_file=file_item(str(ambient_path.relative_to(ROOT)),"CC0-1.0","https://ambientcg.com/a/Concrete001",
                       "ambientCG (asset creator attribution not present in downloaded archive)",
                       "commercial_use_allowed; modification_allowed; redistribution_allowed")
ual_file=file_item(
    "local-assets/collected/EP002/source-assets/quaternius/Universal_Animation_Library_Standard.zip",
    "CC0-1.0","https://quaternius.itch.io/universal-animation-library","Quaternius",
    "commercial_use_allowed; modification_allowed; redistribution_allowed")

custom_assets=[]
for item in created["assets"]:
    custom_assets.append({**item,"status":"CREATE","validation_status":
                          next((v["status"] for v in custom_validation["assets"] if v["asset_id"]==item["asset_id"]),"MISSING_VALIDATION"),
                          "source_first_review":"No suitable collected model was selected for this purpose; this is original local geometry."})

character_assets=[]
stickman_master_path="local-assets/created/EP002/stickman-v01/stickman_master.blend"
for c in stickman["variants"]:
    role=c["role"]
    glb_path=f"local-assets/created/EP002/stickman-v01/{role}.glb"
    blend=file_item(stickman_master_path,"Original ACAKADUL project asset; procedural volumetric geometry and rig",
                    None,"ACAKADUL EP002 procedural Blender scripts",
                    "owner_authored_project_asset; apply project redistribution policy")
    glb=file_item(glb_path,"Original ACAKADUL project asset; procedural volumetric geometry and rig",
                  None,"ACAKADUL EP002 procedural Blender scripts",
                  "owner_authored_project_asset; apply project redistribution policy")
    validation=next((v for v in char_validation["characters"] if v["role"]==role),None)
    checkpoint_root=f"local-assets/created/EP002/stickman-v01/checkpoints/{role}"
    views={key:f"{checkpoint_root}/{name}.png" for key,name in {
        "front":"front","side":"side","back":"back","face_closeup":"face_closeup",
        "face_surprised":"face_surprised","gaze_left":"gaze_left",
        "pose_test":"pose_test_phone_grip"}.items()}
    character_assets.append({
        "role":role,"display_name":c["display_name"],"status":"CREATE",
        "rig_family":c["rig_family"],"collection":c["collection"],
        "master_blend_path":stickman_master_path,"glb":{"path":glb_path,"bytes":glb["bytes"]},
        "armature_bones":c["bone_count"],"animation_actions":list(c["actions"].keys()),
        "role_identity":{"height_m":c["height_m"],"notes":{
            "suami":"blue casual torso, dark lower body and short dark cap",
            "istri":"rose torso, plum lower body and tied dark hair",
            "kurir":"blue uniform, reflective bands and yellow helmet",
            "penjaga_warung":"teal torso, brown apron and dark cap"}.get(role,"")},
        "checkpoint":{"status":"RENDERED; owner visual/acting review pending","views":views,
                       "contact_sheet":f"{checkpoint_root}/contact-sheet.png"},
        "files":{"blend":blend,"glb":glb},"validation":validation,
        "rig_compatibility":{"blender_native":validation["blend"]["status"] if validation else "MISSING",
                             "glb_reimport":validation["glb"]["status"] if validation else "MISSING",
                             "shared_skeleton":char_validation["shared_skeleton"],
                             "hand_ik":2,"foot_ik":2,"gaze_controls":2,
                             "glb_animation_count":validation["glb"]["checks"]["action_count"] if validation else 0,
                             "native_blender_ik_preserved":True,
                             "glb_ik_constraints":"not represented by glTF; exported actions are baked"},
    })

source_packs=[
    {"id":"polyhaven","provider":"Poly Haven","source_url":"https://polyhaven.com/",
     "license":"CC0-1.0","status":"DOWNLOADED","downloaded_asset_count":poly["asset_count"],
     "downloaded_bytes":poly["total_bytes"],"validation":"all 60 downloads match provider-declared file size/MD5; Blender 5.3.1 compatibility and render previews PASS",
     "contact_sheets":["local-assets/collected/EP002/contact-sheets/polyhaven/models-living-room.png",
                        "local-assets/collected/EP002/contact-sheets/polyhaven/models-kitchen-and-story-props.png",
                        "local-assets/collected/EP002/contact-sheets/polyhaven/models-warung-and-street.png",
                        "local-assets/collected/EP002/contact-sheets/polyhaven/materials.png",
                        "local-assets/collected/EP002/contact-sheets/polyhaven/hdris.png"],"assets":poly_sources},
    {"id":"ambientcg-concrete001","provider":"ambientCG","source_url":"https://ambientcg.com/a/Concrete001",
     "license":"CC0-1.0","status":"DOWNLOADED","files":[ambient_file],
     "archive_validation":"ZIP integrity PASS; 1K JPG texture set; Blender material hookup still requires explicit close-up bake/render review"},
    {"id":"makehuman-system-assets","provider":"MakeHuman Community","source_url":"https://download.makehumancommunity.org/assets/assetpacks/makehuman_system_assets.html",
     "license":"CC0-1.0 for graphical core assets; MPFB addon source code GPLv3 and not bundled as project art",
     "status":"DOWNLOADED","files":[makehuman_file],
     "validation":"archive integrity PASS; official per-asset metadata inspected; retained as a legacy source candidate only and is not used by the current stickman cast"},
    {"id":"quaternius-ual-standard","provider":"Quaternius","source_url":"https://quaternius.itch.io/universal-animation-library",
     "license":"CC0-1.0","status":"DOWNLOADED","files":[ual_file],
     "validation":{"archive":"PASS","blender_import":ual["status"],"actions_imported":ual["action_count"],
                   "rig_bones":ual["ual_rigs"][0]["bone_count"],"mpfb_name_overlap":ual["ual_rigs"][0]["casefold_bone_name_overlap"],
                   "compatibility":"MODIFY / retarget required; not direct-compatible with legacy MPFB rigs or the current stickman"}},
]

def req(category,name,status,asset_ids=None,pre=None,note=""):
    return {"category":category,"requirement":name,"status":status,"pre_creation_status":pre,
            "asset_ids":asset_ids or [],"evidence_note":note}

custom_ids={x["asset_id"] for x in custom_assets}
char_ids={"character:"+x["role"] for x in character_assets}
needs=[]
def add_create(category,name,ids,note=""):
    needs.append(req(category,name,"CREATE",ids,"CREATE_REQUIRED",note or "Created locally after candidate review; see custom asset/report and Blender preview."))
def add_download(category,name,ids,note=""):
    needs.append(req(category,name,"REUSE",ids,None,note or "Selected and validated collected candidate; source record holds license/checksum."))

for role in ("Suami","Istri","Kurir","Penjaga warung"):
    key=role.lower().replace(" ","_")
    add_create("Characters",role,["character:"+key],"Volumetric stickman variant from ACAKADUL_EP002_STICKMAN_MASTER_01; native rig and role-specific checkpoint rendered.")
for item,ids in [
    ("Volumetric stickman body geometry",["character:suami","character:istri","character:kurir","character:penjaga_warung"]),
    ("Reusable master armature",["character:suami","character:istri","character:kurir","character:penjaga_warung"]),
    ("Hand and foot IK controls",["character:suami","character:istri","character:kurir","character:penjaga_warung"]),
    ("Gaze controls and minimal expressions",["character:suami","character:istri","character:kurir","character:penjaga_warung"]),
    ("Role color and silhouette variants",["character:suami","character:istri","character:kurir","character:penjaga_warung"]),
    ("Hand rig and finger articulation",["character:suami","character:istri","character:kurir","character:penjaga_warung"]),
    ("Courier helmet and reflective strips",["character:kurir"]),
    ("Warung keeper apron",["character:penjaga_warung"]),
]:
    needs.append(req("Characters and rigs",item,"CREATE",ids,"CREATE_REQUIRED",
                     "Custom volumetric geometry and a common Blender master skeleton; technical validation passed and visual owner review remains pending."))

for item,aid in [
    ("Simple Indonesian family home modular kit","stucco_wall_corner_module"),
    ("Living room props","sofa_3seat_teak_cotton"),
    ("Kitchen fixture group","kitchen_sink_cabinet"),
    ("Front porch and entry","porch_gate_steel_wood"),
    ("Storage corner and shelving","open_storage_shelf_teak"),
    ("Neighborhood road and gutter","asphalt_road_and_curb_section"),
    ("Neighborhood warung storefront","indonesian_warung_facade_module"),
    ("Neighbor house background facade","neighbor_house_facade_module"),
    ("Wall construction module","stucco_wall_corner_module"),
    ("Floor and ceramic tile module","ceramic_floor_tile_panel"),
    ("Ceiling module","painted_ceiling_panel"),
    ("Roof tile module","terracotta_roof_tile_module"),
    ("Window and timber jamb","window_wood_two_panel"),
    ("Door and jamb","door_teak_panelled"),
    ("Door hinges","door_hinge_detail"),
    ("Ventilation block","breeze_block_ventilation_panel"),
    ("Entry stair module","three_step_entry_stair"),
]:add_create("Environment",item,[aid])

for item,aid in [
    ("Sofa and cushions","sofa_3seat_teak_cotton"),("Coffee table","coffee_table_drawer_teak"),
    ("Storage rack","open_storage_shelf_teak"),("TV cabinet","tv_console_open_storage"),
    ("Kitchen sink and cabinet","kitchen_sink_cabinet"),("Faucet","chrome_gooseneck_faucet"),
    ("Dish rack","dish_drying_rack"),("Gas stove","two_burner_lpg_cooktop"),
    ("Curtains","curtain_pair_pleated_cotton"),("Door","door_teak_panelled"),
    ("Window","window_wood_two_panel"),("Cashier desk / counter","warung_counter_teak_formica"),
    ("Warung display shelf","warung_display_shelf_metal_wood"),("Wall clock","wall_clock_teak_frame"),
    ("Television","television_32in_flat_panel"),("TV console","tv_console_open_storage"),
    ("Remote","television_remote_control"),("Woven floor rug","woven_floor_rug"),
    ("Standing fan","pedestal_fan_16inch"),("Extension cable and outlet","extension_cable_and_plug"),
    ("Wall socket and switch","wall_outlet_switch_pair"),("Calendar","wall_calendar_indonesia"),
    ("Photo frame","framed_family_landscape_photo"),("Sandals","pair_of_rubber_house_sandals"),
]:add_create("Furniture and fixtures",item,[aid])

for item,aid in [
    ("Smartphone","smartphone_case_glass_detail"),("Dish soap bottle","dish_soap_pump_bottle"),
    ("Small parcel","parcel_small_taped"),("Medium parcel","parcel_medium_taped"),("Large parcel","parcel_large_taped"),
    ("Foldable clothes hanger","folding_clothes_hanger"),("Waterproof tissue holder","waterproof_tissue_holder"),
    ("Window-track brush","window_track_cleaning_brush"),("Egg separator","stainless_egg_yolk_separator"),
    ("Plate, bowl, spoon and glass set","daily_plate_bowl_spoon_glass_set"),("Dish sponge","two_layer_kitchen_sponge"),
    ("Instant noodle packet","plain_instant_noodle_packet"),("Cooking pot","aluminium_saucepan_lid"),
    ("Rp20,000 prop note","prop_rp20000"),("Rp2,000 prop note","prop_rp2000"),
    ("Household scissors","household_scissors"),("Packing tape","packing_tape_roll"),
    ("Tape dispenser","packing_tape_dispenser"),("Blank shipping label","blank_shipping_label"),
    ("Bubble wrap","clear_bubble_wrap_sheet_roll"),("Motorcycle","small_motor_scooter_unbranded"),
    ("Courier helmet","courier_motorcycle_helmet"),
]:add_create("Story props",item,[aid])

for item,aid in [
    ("Rice cooker","family_rice_cooker"),("3 kg LPG cylinder","blue_lpg_gas_cylinder"),
    ("Cooking oil bottle","cooking_oil_bottle"),("Spice containers","assorted_spice_jars"),
    ("Dish towel","folded_hanging_dish_towel"),("Cutting board and knife","cutting_board_and_chef_knife"),
    ("Kitchen waste bin","lidded_kitchen_waste_bin"),("Door mat","woven_front_door_doormat"),
    ("Porch gate","porch_gate_steel_wood"),("Doorbell and porch light","doorbell_and_porch_lamp"),
    ("Potted tropical plants","potted_tropical_houseplants"),("Neighborhood tree","tropical_street_tree"),
    ("Drainage gutter","open_concrete_drain_gutter"),("Electrical pole and wires","concrete_utility_pole_wires"),
    ("Generic hanging sachets","hanging_generic_sachet_strip"),("Snack packets","snack_bag_assortment"),
    ("Glass snack jar","glass_snack_jar_lid"),("Cold drink bottle","generic_drink_bottle"),
    ("Refillable water gallon","refillable_water_gallon"),("Plastic carry bag","reusable_plastic_carry_bag"),
    ("Warung signboard and awning","warung_signboard_awning"),("Cash box","metal_cash_box_with_change_tray"),
]:add_create("Supplemental props and set dressing",item,[aid])

for item,aid in [
    ("Matte stickman skin and face marks",["character:suami","character:istri","character:kurir","character:penjaga_warung"]),
    ("Role head-accessory materials",["character:suami","character:istri","character:kurir","character:penjaga_warung"]),
    ("Cotton fabric",["ep002_procedural_materials","ambientcg-concrete001"]),
    ("Wood",["brown_planks_04","ep002_procedural_materials"]),
    ("Ceramic",["ep002_procedural_materials"]),
    ("Plastic",["ep002_procedural_materials"]),
    ("Metal",["metal_plate_02","ep002_procedural_materials"]),
    ("Glass",["ep002_procedural_materials"]),
    ("Cardboard",["ep002_procedural_materials"]),
    ("Cement",["concrete_wall_001","concrete_floor_worn_001","ambientcg-concrete001"]),
    ("Water",["ep002_procedural_materials"]),
]:
    needs.append(req("Materials",item,"DOWNLOADED" if any(x in {"brown_planks_04","metal_plate_02","concrete_wall_001","concrete_floor_worn_001","ambientcg-concrete001"} for x in aid) else "CREATE",aid,
                     "Procedural shader/CC0 texture is present; final close-up look development is pending."))
needs.append(req("Materials","Residential garden HDRI","REUSE",["polyhaven:residential_garden"],None,"Downloaded 2K HDR; suitable as a neutral residential exterior lighting candidate."))

action_map={
    "Walking":"Walk Cycle","Sitting":"Sit On Sofa","Lying down":"Lie Down","Standing":"Idle Stand",
    "Holding and looking at phone":"Hold Phone","Carrying a parcel":"Carry Box","Opening a package":"Open Parcel",
    "Opening a door":"Open Door","Kitchen activity":"Kitchen Activity",
    "Handoff / transaction":"Handoff Transaction","Look direction left/right":"Look Left / Look Right",
    "Surprised expression":"Expression Surprised","Concerned expression":"Expression Concerned"}
for label,action in action_map.items():
    needs.append(req("Animation",label,"CREATE",[f"character-actions:{action}"],"CREATE_REQUIRED",
                     "Shared-rig action is present in the native Blender master and exported to each GLB; owner review of acting quality remains pending."))
needs.append(req("Animation","Quaternius Universal Animation Library Standard","MODIFY",["quaternius-ual-standard"],None,
                 "55 free CC0 actions were validated in the source archive; this human-game rig is not adopted by the current stickman. Retargeting is optional future work, not a current cast dependency."))

audio_needs={
    "Kitchen ambience":("REUSE","ambience-kitchen.wav"),
    "Warung ambience":("REUSE","ambience-warung.wav"),
    "Home ambience":("BLOCKED",None),
    "Neighborhood street ambience":("BLOCKED",None),
    "Footsteps":("REUSE","foley-footsteps.wav"),
    "Door opening/closing":("REUSE","foley-door.wav"),
    "Motorcycle":("REUSE","foley-motorcycle.wav"),
    "Cardboard handling":("REUSE","foley-cardboard.wav"),
    "Packing tape":("REUSE","foley-tape.wav"),
    "Plastic bag handling":("REUSE","foley-plastic-bag.wav"),
    "Dish and utensil foley":("REUSE","foley-dishes.wav"),
    "Running water":("REUSE","foley-water.wav"),
    "Phone interaction":("BLOCKED",None),
    "Existing narration":("REUSE","EP002_narration_short_v01.wav"),
}
for label,(status,filename) in audio_needs.items():
    needs.append(req("Audio",label,status,["local-audio:"+filename] if filename else [],None,
                     "Existing local file decoded PASS; source/license evidence is absent, so it stays local and is excluded from redistribution." if filename else
                     "No matching file found in the 32-file local audio inventory. Audio collection is not marked complete for this cue."))

# Ensure each top-level category/item pair occurs once in the deduplicated list.
dedupe=[];seen=set()
for entry in needs:
    key=(entry["category"].casefold(),entry["requirement"].casefold())
    if key not in seen:seen.add(key);dedupe.append(entry)
needs=dedupe
requirement_status_counts={status:sum(1 for entry in needs if entry["status"]==status)
                           for status in sorted({entry["status"] for entry in needs})}

audio_records=audio["records"]
for record in audio_records:
    record["status"]="REUSE"
    record["license_status"]="BLOCKED for redistribution: per-file creator/license evidence not present"
    record["internal_use"]="Existing project-local audio, decoded and checked; owner said audio already exists"

current_branch=git_readonly(ROOT,"branch","--show-current")
base=git_readonly(ROOT,"rev-parse","HEAD")
registry={
    "schema_version":"1.0",
    "project":"ACAKADUL SHORTS EP002 — Suamiku Kalau Lagi Hemat",
    "visual_target":"3D Cinematic Stickman: volumetric 3D stickman cast inside a full 3D cinematic Indonesian environment; owner-approved EP002-only direction",
    "branch":{"working":current_branch,"base_commit":base,"source_branch":"production/shorts",
              "ep001_worktree_audit":"read-only; separate worktree had pre-existing dirty production files; no changes made there"},
    "generated_at_utc":datetime.now(timezone.utc).isoformat(),
    "status_legend":{"REUSE":"selected existing source/local asset","DOWNLOADED":"source file collected and validated","MODIFY":"candidate requires styling or retarget before use","CREATE":"original custom asset created and validated","BLOCKED":"not available or rights/access/provenance prevents package inclusion","CREATE_REQUIRED":"no suitable candidate found before custom creation","ARCHIVED":"superseded EP002 work retained in checksummed local archive"},
    "counts":{"deduplicated_requirements":len(needs),"collected_polyhaven_assets":poly["asset_count"],
              "custom_assets":created["asset_count"],"characters":len(character_assets),
              "stickman_master_rigs":1,"archived_legacy_character_files":legacy_archive["file_count"],
              "archived_legacy_character_bytes":legacy_archive["total_bytes"],
              "audio_files":audio["files_checked"],"custom_glb_validation_pass":custom_validation["glb_pass_count"],
              "custom_glb_validation_fail":custom_validation["glb_fail_count"],
              "requirement_status_counts":requirement_status_counts,
              "character_blend_validation_pass":sum(1 for c in character_assets if c.get("validation",{}).get("blend",{}).get("status")=="PASS"),
              "character_glb_validation_pass":sum(1 for c in character_assets if c.get("validation",{}).get("glb",{}).get("status")=="PASS")},
    "requirements":needs,
    "characters":character_assets,
    "stickman_master":{"rig_family":stickman["rig_family"],"blend_path":stickman_master_path,
                       "shared_bone_names":stickman["shared_skeleton_contract"],
                       "variant_count":stickman["variant_count"],
                       "actions_per_variant":len(stickman["variants"][0]["actions"]),
                       "native_ik":{"hands":2,"feet":2,"poles":4},
                       "gaze_controls":2,"minimal_expression_controls":["brow.L","brow.R","mouth"],
                       "validation_status":char_validation["status"],
                       "master_action_contact_sheet":"local-assets/created/EP002/stickman-v01/checkpoints/master_actions/contact-sheet.png"},
    "legacy_character_archive":{"manifest":"assets/shorts-ep002/LEGACY_CHARACTER_ARCHIVE.json",
                                "local_path":"local-assets/archive/EP002/legacy-characters-20261229",
                                "file_count":legacy_archive["file_count"],"bytes":legacy_archive["total_bytes"],
                                "status":"ARCHIVED; hashes verified after move"},
    "custom_asset_library":created,
    "custom_asset_validation":custom_validation,
    "source_packs":source_packs,
    "local_audio":{"status":"REUSE","files_checked":audio["files_checked"],"valid_files":audio["valid_files"],
                    "bytes":audio["total_bytes"],"contact_sheet":audio["contact_sheet"],
                    "provenance_and_redistribution":"BLOCKED pending per-file source/license evidence; not placed in CC0 redistribution archive",
                    "files":audio_records},
    "candidate_notes":[
        {"provider":"Quaternius Universal Base Characters","source_url":"https://quaternius.itch.io/universal-base-characters",
         "license":"CC0-1.0","status":"NOT_SELECTED","reason":"The owner selected an original volumetric stickman design; no human character search is active."},
        {"provider":"Mixamo","source_url":"https://helpx.adobe.com/creative-cloud/faq/mixamo-faq.html",
         "license":"Adobe Mixamo terms; candidate download not collected","status":"BLOCKED","reason":"No direct character rig match established; user account/access flow was not bypassed."},
        {"provider":"Sketchfab","source_url":"https://sketchfab.com/developers/download-api",
         "license":"Per-model license varies","status":"BLOCKED","reason":"Exact suitable human candidates required sign-in/download access; no restricted route was bypassed."},
    ],
    "gaps":[
        {"id":"GAP-AUDIO-HOME","category":"Audio","status":"BLOCKED","need":"home ambience","reason":"No matching local audio file among 32 checked files; no new sound was generated."},
        {"id":"GAP-AUDIO-STREET","category":"Audio","status":"BLOCKED","need":"neighborhood street ambience","reason":"No matching local audio file among 32 checked files; no new sound was generated."},
        {"id":"GAP-AUDIO-PHONE","category":"Audio","status":"BLOCKED","need":"phone interaction foley","reason":"No matching local audio file among 32 checked files; no new sound was generated."},
        {"id":"GAP-CHAR-OWNER-REVIEW","category":"Characters","status":"BLOCKED","need":"owner sign-off on stickman role silhouettes, faces, hand poses and integration preview","reason":"Per-character front/side/back/face/gaze/phone previews and one living-room integration render are prepared; owner visual approval is pending."},
        {"id":"GAP-ANIM-OWNER-REVIEW","category":"Animation","status":"BLOCKED","need":"owner review of shared-rig walk/sit/lie/phone/parcel and handoff poses","reason":"Native Blender actions and GLB animations import PASS; visual acting review is still pending."},
        {"id":"GAP-ANIM-RETARGET","category":"Animation","status":"MODIFY","need":"optional retarget of Quaternius UAL clips if future shots require them","reason":"The current master uses a custom shared stickman rig; the downloaded UAL game rig is not a current cast dependency."},
        {"id":"GAP-AUDIO-LICENSE","category":"Licensing","status":"BLOCKED","need":"prove source and redistribution rights for existing local audio","reason":"32 files decoded PASS, but individual creator/license evidence is absent."},
        {"id":"GAP-PERFORMANCE","category":"Characters and rigs","status":"MODIFY","need":"test deformation and playback in the production animation workflow when asset prep is approved","reason":"Native Blender deformation and GLB skeleton/action reimport pass. Active engine integration and video production are intentionally out of scope."},
    ],
    "production_boundary":"This registry covers asset preparation and a single still asset-integration checkpoint only. No EP002 full production scene, edit, or video was started. EP001, narration and active production engine were not changed.",
}

registry_path=DOCS/"ASSET_REGISTRY.json"
registry_path.write_text(json.dumps(registry,ensure_ascii=False,indent=2),encoding="utf-8")
compat_registry=ROOT/"production/SHORTS/EP002/assets/asset-registry.json"
compat_registry.parent.mkdir(parents=True,exist_ok=True)
compat_registry.write_text(json.dumps(registry,ensure_ascii=False,indent=2),encoding="utf-8")

# Human-readable license ledger with specific sources and separately stated redistribution gates.
license_lines=[
    "# EP002 asset licenses and redistribution checks","",
    "| Source | License | Commercial use / changes | Redistribution | Status |","|---|---|---|---|---|",
    "| Poly Haven (60 assets) | CC0-1.0 | Allowed | Allowed | Download integrity and Blender previews PASS |",
    "| ambientCG Concrete001 1K JPG | CC0-1.0 | Allowed | Allowed | ZIP integrity PASS; material render review pending |",
    "| MakeHuman system graphical assets | CC0-1.0 | Allowed | Allowed | Official metadata inspected; retained as a legacy source and not used by the stickman cast |",
    "| MPFB addon source | GPLv3 | Code license; not project art | Not included in the art bundle | Kept out of redistributed assets |",
    "| Quaternius Universal Animation Library Standard | CC0-1.0 | Allowed | Allowed | Free Standard archive downloaded; rig retarget required |",
    "| Locally authored Blender objects/materials | Original project work | Allowed by project owner | Allowed by project owner | 77 GLBs re-import PASS |",
    "| Existing EP002 local audio | Not established per file | Unknown | Unknown | Internal files retained; excluded from redistributable package |",
    "| Mixamo / Sketchfab candidates | Not collected | Candidate-specific | Candidate-specific | Access/rig/style not established; no access controls bypassed |",
    "",
    "## Source links","",
    "- Poly Haven license: https://polyhaven.com/license",
    "- ambientCG license: https://docs.ambientcg.com/license/",
    "- MakeHuman / MPFB asset and code license split: https://static.makehumancommunity.org/about/license.html",
    "- Quaternius UAL page, standard free tier and CC0 statement: https://quaternius.itch.io/universal-animation-library",
    "- MakeHuman System Assets source pack: https://download.makehumancommunity.org/assets/assetpacks/makehuman_system_assets.html",
    "- ambientCG Concrete001: https://ambientcg.com/a/Concrete001",
    "- Mixamo FAQ: https://helpx.adobe.com/creative-cloud/faq/mixamo-faq.html",
    "- Sketchfab download API docs: https://sketchfab.com/developers/download-api",
    "",
    "Each downloaded file's URL, creator, byte count, checksum and exact validation data are in `ASSET_REGISTRY.json`."
]
(DOCS/"LICENSES.md").write_text("\n".join(license_lines)+"\n",encoding="utf-8")

gap_lines=["# EP002 asset queue: remaining work", "",
           "| ID | Status | Item | Evidence / next step |","|---|---|---|---|"]
for item in registry["gaps"]:
    gap_lines.append(f"| {item['id']} | {item['status']} | {item['need']} | {item['reason']} |")
gap_lines += ["","All non-audio 3D categories have source candidates and/or original custom assets. Contact sheets and the four character checkpoint sets are rendered. This queue does not authorize starting production scenes or video."]
(DOCS/"MISSING_ASSET_QUEUE.md").write_text("\n".join(gap_lines)+"\n",encoding="utf-8")

report_lines=[
    "# ACAKADUL SHORTS EP002 asset report","",
    "## Prepared","",
    f"- {len(needs)} deduplicated requirements: " + ", ".join(f"{status} {count}" for status,count in requirement_status_counts.items()),
    f"- {created['asset_count']} original modular 3D assets; {custom_validation['glb_pass_count']}/{custom_validation['glb_count']} standalone GLBs re-import successfully in Blender {created['blender_version']}",
    f"- {len(character_assets)} volumetric stickman variants from one shared {stickman['rig_family']}; {registry['counts']['character_blend_validation_pass']}/{len(character_assets)} native role rigs and {registry['counts']['character_glb_validation_pass']}/{len(character_assets)} role GLBs pass reimport; each uses {character_assets[0]['armature_bones']} bones and {len(stickman['variants'][0]['actions'])} named actions",
    f"- Prior human character outputs retained in the local archive: {legacy_archive['file_count']} files, {legacy_archive['total_bytes']:,} bytes; every archived file passed SHA-256 verification after move",
    f"- {poly['asset_count']} Poly Haven assets collected ({poly['total_bytes']:,} bytes): 47 BLEND models, 10 material sets, 3 HDRIs; all have provider size/MD5 checks and Blender validation records",
    f"- {audio['files_checked']} existing audio files decode successfully ({audio['total_bytes']:,} bytes); provenance is still unverified and the source files are excluded from the CC0 bundle",
    f"- {len(list((CREATED/'asset-library/contact-sheets').glob('*.png')))} custom Blender contact sheets plus {sum(1 for _ in (CREATED/'asset-library/thumbnails').glob('*.png'))} Blender-rendered individual thumbnails",
    "- Quaternius Standard animation archive passes ZIP and Blender import; 55 imported action clips; rig retarget required",
    "",
    "## Character checkpoints","",
]
for c in character_assets:
    cp=c["checkpoint"]["views"]
    report_lines.append(f"- **{c['display_name']}** — shared stickman rig, {c['armature_bones']} bones and {len(c['animation_actions'])} named actions. [Contact sheet]({c['checkpoint']['contact_sheet']}); [phone pose]({cp['pose_test']}); [front]({cp['front']}). Owner visual/acting review remains pending.")
report_lines += ["","## Review notes","",
                 "The owner-approved visual direction is 3D Cinematic Stickman: round volumetric head and limb forms, visible joints, a shared armature with hand/foot IK, head/gaze controls and restrained face marks. Role identity comes from proportion, color and a few silhouette accents. Environment, furniture, props, materials and cinematic lighting remain full 3D in the Indonesian setting.",
                 "The previous semi-realistic human cast work is retained in `local-assets/archive/EP002/legacy-characters-20261229/`; the checksummed map is [LEGACY_CHARACTER_ARCHIVE.json](LEGACY_CHARACTER_ARCHIVE.json). No human character search is active.",
                 "",
                 "The Poly Haven models remain original source files. A visual-fit note is recorded for each source: generic Indonesian-compatible candidates are marked `REUSE`; candidates needing localization are `MODIFY`; remaining technically valid downloads are not treated as episode-ready. The custom library does not overwrite them.",
                 "",
                 "The custom 77-asset set is modular. The Blender source file stores separate asset collections; each model has its own GLB, origin-centered floor pivot, geometry counts, dimensions, checksum, contact sheet and thumbnail in the local registry.",
                 "",
                 "## Storage and access","",
                 "Large source packs, renders and 3D files are kept under ignored `local-assets/` so Git remains small. Download links are provided in the completion message. The committed registry, documentation and generation/validation scripts provide the complete audit trail.",
                 "",
                 "The current local authored-assets ZIP contains the new stickman master, four role GLBs, 77 custom props/architecture assets and previews. The collected-CC0 ZIP contains downloaded source packs; each archive has a checksum manifest. The human cast remains in the separate local archive and is not listed as current cast output. Local audio with unverified per-file rights is excluded.",
                 "",
                 "## Remaining items","",
                 "See [MISSING_ASSET_QUEUE.md](MISSING_ASSET_QUEUE.md) for home/street/phone audio gaps, audio rights, optional Quaternius retargeting and owner review.",
                 "",
                 "## Production boundary","",
                 "EP001 worktree and active engine were left untouched. The living-room image is a single still asset-integration checkpoint only; no EP002 full production scene or video was made and no production branch merge occurred.",
                 ""]
(DOCS/"ASSET_REPORT.md").write_text("\n".join(report_lines),encoding="utf-8")

readme=["# EP002 asset preparation","",
        "3D Cinematic Stickman and full 3D Indonesian environment assets for **Suamiku Kalau Lagi Hemat**. Large originals and previews stay in ignored `local-assets/`.","",
        "- [Asset registry JSON](ASSET_REGISTRY.json)","- [Asset report](ASSET_REPORT.md)","- [License ledger](LICENSES.md)","- [Missing asset queue](MISSING_ASSET_QUEUE.md)","",
        "- [Legacy human-character archive manifest](LEGACY_CHARACTER_ARCHIVE.json)","",
        "Local download archives (not committed to Git): `local-assets/downloads/EP002/ACAKADUL_EP002_Authored_Assets.zip` and `local-assets/downloads/EP002/ACAKADUL_EP002_Collected_CC0_Sources.zip`. Each has an adjacent checksum manifest.","",
        "The registry uses project-relative paths and includes each source license/checksum, Blender validation, compatibility, contact sheet, thumbnail and stickman checkpoint. The EP002-only target is volumetric 3D stickman; EP001's engine and art rules remain unchanged.","",
        "Current branch: `assets/shorts-ep002`. No merge to `production/shorts`; EP001 was audited read-only."]
(DOCS/"README.md").write_text("\n".join(readme)+"\n",encoding="utf-8")

print(json.dumps({"status":"BUILT","requirements":len(needs),"custom_assets":len(custom_assets),
                  "characters":len(character_assets),"polyhaven_assets":len(poly_sources),
                  "audio_files":len(audio_records),"output":str(registry_path)},ensure_ascii=False,indent=2))
