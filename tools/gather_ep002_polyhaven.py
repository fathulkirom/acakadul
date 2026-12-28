"""Download curated Poly Haven CC0 source assets for EP002 asset review.

Files remain in ignored local-assets/ and are never added to a production scene.
The downloader uses Poly Haven's public, free API and verifies API MD5 plus a
local SHA-256 for every downloaded file.
"""
from __future__ import annotations

import hashlib
import json
import time
import urllib.request
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "local-assets/collected/EP002/source-assets/polyhaven"
REPORT = OUT / "download-report.json"
USER_AGENT = "ACAKADUL-EP002-asset-audit/1.0 (public CC0 asset collection)"
API = "https://api.polyhaven.com"

MODELS = {
    "living-room": [
        "sofa_02", "modern_arm_chair_01", "plastic_monobloc_chair_01",
        "coffee_table_round_01", "modern_wooden_cabinet",
        "wooden_display_shelves_01", "steel_frame_shelves_03",
        "wall_clock", "ceiling_fan", "television_02", "Television_01",
        "ArmChair_01", "GreenChair_01", "WoodenChair_01", "SchoolChair_01",
        "wooden_bookshelf_worn",
    ],
    "kitchen-and-story-props": [
        "cardboard_box_01", "all_purpose_cleaner", "plastic_bottle_gallon",
        "small_lpg_tank", "electric_stove", "ceramic_pot",
        "wooden_bowl_02", "wooden_spoon", "fish_knife", "plastic_container",
        "carved_wooden_plate", "brass_pot_01", "pot_enamel_01",
        "multi_cleaner_bottle", "bleach_bottle",
    ],
    "warung-and-street": [
        "CashRegister_01", "potted_plant_01", "pachira_aquatica_01",
        "tree_small_02", "modular_electric_cables", "modular_electricity_poles",
        "modular_chainlink_fence", "modular_metal_gutter", "street_lamp_01",
        "water_manhole_cover", "street_lamp_02", "metal_trash_can",
        "potted_plant_02", "potted_plant_04", "long_life_food",
        "russian_food_cans_01",
    ],
}

TEXTURES = [
    "concrete_wall_001", "concrete_floor_worn_001", "clay_roof_tiles_02",
    "bamboo_wall_02", "brown_planks_04", "cotton_jersey",
    "metal_plate_02", "polystyrene", "hessian_380", "beige_wall_001",
]
HDRIS = ["residential_garden", "rainforest_trail", "comfy_cafe"]


def get_json(url: str) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=60) as response:
        return json.load(response)


def fetch_file(url: str, target: Path, expected_size: int, expected_md5: str) -> dict:
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists():
        data = target.read_bytes()
    else:
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        with urllib.request.urlopen(req, timeout=120) as response:
            data = response.read()
        temporary = target.with_suffix(target.suffix + ".part")
        temporary.write_bytes(data)
        temporary.replace(target)
    md5 = hashlib.md5(data).hexdigest()
    sha256 = hashlib.sha256(data).hexdigest()
    checks = {
        "actual_bytes": len(data),
        "expected_bytes": expected_size,
        "size_matches": len(data) == expected_size,
        "actual_md5": md5,
        "expected_md5": expected_md5,
        "md5_matches": md5.lower() == expected_md5.lower(),
        "sha256": sha256,
        "path": str(target.relative_to(ROOT)),
    }
    if not checks["size_matches"] or not checks["md5_matches"]:
        raise RuntimeError(f"Source file failed checksum validation: {target}")
    return checks


def relative_include_path(raw: str) -> Path:
    pure = PurePosixPath(raw)
    if pure.is_absolute() or ".." in pure.parts:
        raise RuntimeError(f"Unsafe source asset path from provider: {raw}")
    return Path(*pure.parts)


def download_model(asset_id: str, group: str, metadata: dict) -> dict:
    file_info = get_json(f"{API}/files/{asset_id}")
    try:
        model = file_info["blend"]["2k"]["blend"]
    except KeyError as exc:
        raise RuntimeError(f"No 2K Blender source file for Poly Haven model {asset_id}") from exc
    folder = OUT / "models" / group / asset_id
    main_name = Path(model["url"].split("/")[-1])
    files = [fetch_file(model["url"], folder / main_name, model["size"], model["md5"])]
    for include_name, include in model.get("include", {}).items():
        files.append(fetch_file(
            include["url"], folder / relative_include_path(include_name),
            include["size"], include["md5"],
        ))
    return {
        "asset_id": asset_id,
        "name": metadata.get("name", asset_id),
        "group": group,
        "creator": metadata.get("authors", {}),
        "source_url": f"https://polyhaven.com/a/{asset_id}",
        "provider": "Poly Haven",
        "license": "CC0-1.0",
        "commercial_use": "allowed",
        "modification": "allowed",
        "redistribution": "allowed",
        "format": "BLEND",
        "texture_resolution": "2K",
        "triangles_reported": metadata.get("polycount"),
        "dimensions_mm_reported": metadata.get("dimensions"),
        "files": files,
        "total_bytes": sum(item["actual_bytes"] for item in files),
        "technical_validation": "download size and API MD5 verified; Blender open and visual review pending",
    }


def download_texture(asset_id: str, metadata: dict) -> dict:
    file_info = get_json(f"{API}/files/{asset_id}")
    folder = OUT / "materials" / asset_id
    files = []
    for map_name, resolutions in file_info.items():
        if map_name in {"blend", "gltf", "mtlx"} or "2k" not in resolutions:
            continue
        formats = resolutions["2k"]
        if "jpg" not in formats:
            continue
        item = formats["jpg"]
        suffix = Path(item["url"]).suffix
        files.append(fetch_file(item["url"], folder / (map_name + suffix), item["size"], item["md5"]))
    if not files:
        raise RuntimeError(f"No 2K JPG texture maps found for {asset_id}")
    return {
        "asset_id": asset_id,
        "name": metadata.get("name", asset_id),
        "creator": metadata.get("authors", {}),
        "source_url": f"https://polyhaven.com/a/{asset_id}",
        "provider": "Poly Haven",
        "license": "CC0-1.0",
        "commercial_use": "allowed",
        "modification": "allowed",
        "redistribution": "allowed",
        "format": "PBR texture set",
        "resolution": "2K JPG maps",
        "files": files,
        "total_bytes": sum(item["actual_bytes"] for item in files),
        "technical_validation": "download size and API MD5 verified; material render review pending",
    }


def download_hdri(asset_id: str, metadata: dict) -> dict:
    file_info = get_json(f"{API}/files/{asset_id}")
    item = file_info["hdri"]["2k"]["hdr"]
    folder = OUT / "hdris" / asset_id
    target = folder / Path(item["url"].split("/")[-1])
    file_check = fetch_file(item["url"], target, item["size"], item["md5"])
    return {
        "asset_id": asset_id,
        "name": metadata.get("name", asset_id),
        "creator": metadata.get("authors", {}),
        "source_url": f"https://polyhaven.com/a/{asset_id}",
        "provider": "Poly Haven",
        "license": "CC0-1.0",
        "commercial_use": "allowed",
        "modification": "allowed",
        "redistribution": "allowed",
        "format": "HDR",
        "resolution": "2K",
        "files": [file_check],
        "total_bytes": file_check["actual_bytes"],
        "technical_validation": "download size and API MD5 verified; Blender environment render review pending",
    }


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    model_index = get_json(f"{API}/assets?type=models")
    texture_index = get_json(f"{API}/assets?type=textures")
    hdri_index = get_json(f"{API}/assets?type=hdris")
    records: list[dict] = []
    for group, ids in MODELS.items():
        for asset_id in ids:
            if asset_id not in model_index:
                raise RuntimeError(f"Poly Haven model not found: {asset_id}")
            records.append(download_model(asset_id, group, model_index[asset_id]))
            print(f"DOWNLOADED model {asset_id}", flush=True)
            time.sleep(0.08)
    for asset_id in TEXTURES:
        if asset_id not in texture_index:
            raise RuntimeError(f"Poly Haven texture not found: {asset_id}")
        records.append(download_texture(asset_id, texture_index[asset_id]))
        print(f"DOWNLOADED material {asset_id}", flush=True)
        time.sleep(0.08)
    for asset_id in HDRIS:
        if asset_id not in hdri_index:
            raise RuntimeError(f"Poly Haven HDRI not found: {asset_id}")
        records.append(download_hdri(asset_id, hdri_index[asset_id]))
        print(f"DOWNLOADED HDRI {asset_id}", flush=True)
        time.sleep(0.08)
    payload = {
        "schema_version": "1.0",
        "project": "ACAKADUL SHORTS EP002",
        "purpose": "source asset collection and review only; not a production scene",
        "source": "Poly Haven public API",
        "source_license": "CC0-1.0; provider-wide license checked at https://polyhaven.com/en/license",
        "asset_count": len(records),
        "total_bytes": sum(r["total_bytes"] for r in records),
        "assets": records,
    }
    REPORT.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({"report": str(REPORT), "asset_count": len(records), "total_bytes": payload["total_bytes"]}, indent=2))


if __name__ == "__main__":
    main()
