"""Build local review/download archives for collected and authored EP002 assets."""
from __future__ import annotations

import hashlib
import json
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "local-assets/downloads/EP002"
OUT.mkdir(parents=True, exist_ok=True)
DOCS = ROOT / "assets/shorts-ep002"
CREATED = ROOT / "local-assets/created/EP002"
COLLECTED = ROOT / "local-assets/collected/EP002"


def add_tree(files: set[Path], folder: Path, *, suffixes: set[str] | None = None) -> None:
    for path in folder.rglob("*"):
        if path.is_file() and (suffixes is None or path.suffix.lower() in suffixes):
            files.add(path)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def package(name: str, paths: set[Path], description: str, rights_note: str) -> dict:
    archive = OUT / name
    entries = sorted(paths, key=lambda path: str(path.relative_to(ROOT)))
    manifest_items = []
    with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_STORED, allowZip64=True) as zf:
        zf.writestr("DOWNLOAD_README.txt", f"{description}\n\n{rights_note}\n")
        for path in entries:
            if not path.is_file():
                continue
            relative = str(path.relative_to(ROOT))
            zf.write(path, relative)
            manifest_items.append({"path": relative, "bytes": path.stat().st_size,
                                   "sha256": sha256(path)})
    with zipfile.ZipFile(archive) as zf:
        damaged = zf.testzip()
    archive_hash = sha256(archive)
    result = {"archive": str(archive.relative_to(ROOT)), "bytes": archive.stat().st_size,
              "sha256": archive_hash, "file_count": len(manifest_items),
              "zip_integrity": "PASS" if damaged is None else f"FAIL: {damaged}",
              "files": manifest_items}
    (OUT / f"{archive.stem}.manifest.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if damaged:
        raise RuntimeError(f"ZIP check failed: {damaged}")
    return result


custom_files: set[Path] = set()
for file in (DOCS / "README.md", DOCS / "ASSET_REGISTRY.json", DOCS / "ASSET_REPORT.md", DOCS / "LICENSES.md",
             DOCS / "MISSING_ASSET_QUEUE.md", DOCS / "LEGACY_CHARACTER_ARCHIVE.json"):
    custom_files.add(file)
for file in (ROOT / "production/SHORTS/EP002/PRODUCTION_PACKAGE_DRAFT.md",
             ROOT / "production/SHORTS/EP002/assets/ACCEPTANCE_CRITERIA.md",
             ROOT / "production/SHORTS/EP002/assets/CINEMATIC_ENGINE_AUDIT.md"):
    custom_files.add(file)
for file in (CREATED / "asset-library/ep002_modular_asset_library.blend",
             CREATED / "asset-library/ep002_procedural_materials.blend",
             CREATED / "asset-library/generated-asset-library-report.json",
             CREATED / "asset-library/validation.json"):
    custom_files.add(file)
add_tree(custom_files, CREATED / "asset-library/glb", suffixes={".glb"})
add_tree(custom_files, CREATED / "asset-library/thumbnails", suffixes={".png"})
add_tree(custom_files, CREATED / "asset-library/contact-sheets", suffixes={".png"})
stickman = CREATED / "stickman-v01"
for filename in ("stickman_master.blend", "stickman-rig-report.json", "stickman-validation.json",
                 "stickman-glb-export-report.json", "checkpoint-render-report.json"):
    custom_files.add(stickman / filename)
for role in ("suami", "istri", "kurir", "penjaga_warung"):
    custom_files.add(stickman / f"{role}.glb")
add_tree(custom_files, stickman / "checkpoints", suffixes={".png"})
add_tree(custom_files, stickman / "integration", suffixes={".png", ".blend", ".json"})

source_files: set[Path] = set()
add_tree(source_files, COLLECTED / "source-assets/polyhaven")
add_tree(source_files, COLLECTED / "contact-sheets/polyhaven", suffixes={".png"})
add_tree(source_files, COLLECTED / "source-assets/makehuman-system-assets")
add_tree(source_files, COLLECTED / "source-assets/quaternius")
add_tree(source_files, ROOT / "local-assets/ambientcg/Concrete001")

custom = package(
    "ACAKADUL_EP002_Authored_Assets.zip", custom_files,
    "EP002 3D Cinematic Stickman assets: one shared master rig, four role GLBs, front/side/back/face/gaze/action checkpoints, a living-room still integration, and 77 authored modular environment/prop assets.",
    "Current stickman geometry and rig were authored procedurally for the ACAKADUL EP002 project. Downloaded source license details are in assets/shorts-ep002/LICENSES.md. Prior human-character work is archived separately. Existing local audio is excluded because per-file rights are not documented.",
)
sources = package(
    "ACAKADUL_EP002_Collected_CC0_Sources.zip", source_files,
    "Collected CC0 source assets: Poly Haven models/materials/HDRIs, the retained MakeHuman source pack (legacy human-cast source only), Quaternius UAL Standard, and ambientCG Concrete001.",
    "Included downloaded source packs have CC0-1.0 terms that allow commercial use, modification and redistribution. Source URLs, checksum and validation notes are in assets/shorts-ep002/ASSET_REGISTRY.json.",
)
print(json.dumps({"status": "PASS", "custom": custom, "sources": sources}, ensure_ascii=False, indent=2))
