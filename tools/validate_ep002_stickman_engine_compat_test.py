#!/usr/bin/env python3
"""Validate the isolated EP002 stickman playback fixture and its render proof.

The active renderer is read-only for this check. This script validates the
four-frame test fixture, records frame hashes, and creates a local contact
sheet. It never edits the production scene, timeline, or engine.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
DEFAULT = ROOT / "local-assets/created/EP002/stickman-master-v09/engine-compatibility"
EXPECTED_FRAMES = [0, 1, 2, 3]


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--fixture-dir", type=Path, default=DEFAULT)
    args = parser.parse_args()
    fixture = args.fixture_dir.expanduser().resolve()
    preview = fixture / "render-preview"
    preflight_path = fixture / "engine-compatibility-preflight.json"
    blend = fixture / "stickman-active-engine-test.blend"
    timeline = fixture / "engine-test-timeline.json"
    checkpoint_path = preview / "render-checkpoint.json"
    for path in (preflight_path, blend, timeline, checkpoint_path):
        if not path.is_file():
            raise SystemExit(f"required engine fixture evidence missing: {path}")

    preflight = load(preflight_path)
    checkpoint = load(checkpoint_path)
    if not all(preflight.get("preflight", {}).values()):
        raise SystemExit("engine fixture preflight contains a failed check")
    if preflight.get("production_engine_source_modified") is not False:
        raise SystemExit("fixture report does not prove the production engine stayed untouched")
    if checkpoint.get("project_sha256") != sha256(blend):
        raise SystemExit("render checkpoint does not match the current saved test fixture")
    if checkpoint.get("timeline_sha256") != sha256(timeline):
        raise SystemExit("render checkpoint does not match the current test timeline")
    if checkpoint.get("sampled_frames") != EXPECTED_FRAMES:
        raise SystemExit(f"expected rendered frame indexes {EXPECTED_FRAMES}, got {checkpoint.get('sampled_frames')}")

    frame_records = []
    cards = []
    for frame in EXPECTED_FRAMES:
        path = preview / f"frame_{frame:06d}.jpg"
        if not path.is_file() or path.stat().st_size == 0:
            raise SystemExit(f"rendered frame missing or empty: {path}")
        with Image.open(path) as source:
            source.verify()
        with Image.open(path) as source:
            image = source.convert("RGB")
            base_resolution = checkpoint["settings"]["resolution"]
            scale = checkpoint["settings"].get("scale", 1.0)
            expected_size = tuple(round(value * scale) for value in base_resolution)
            if image.size != expected_size:
                raise SystemExit(f"unexpected render dimensions for {path.name}: expected {expected_size}, got {image.size}")
            image.thumbnail((270, 480))
            card = Image.new("RGB", (290, 520), "#f7f7f7")
            card.paste(image, ((290 - image.width) // 2, 24))
            ImageDraw.Draw(card).text((8, 5), path.name, fill="#202020")
            cards.append(card)
        frame_records.append({
            "path": path.relative_to(ROOT).as_posix(),
            "bytes": path.stat().st_size,
            "sha256": sha256(path),
            "dimensions": list(image.size),
        })

    sheet_path = preview / "engine-test-contact-sheet.jpg"
    sheet = Image.new("RGB", (290 * len(cards), 520), "#d1d5db")
    for index, card in enumerate(cards):
        sheet.paste(card, (290 * index, 0))
    sheet.save(sheet_path, quality=93)

    report = {
        "schema_version": "1.0",
        "status": "TEST_FIXTURE_RENDERED",
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "scope": "isolated Blender fixture using the unmodified active EP002 renderer",
        "production_engine_source_modified": False,
        "production_scene_modified": False,
        "direct_glb_import_supported_by_renderer": False,
        "fixture_characters": sorted(preflight.get("roles", {})),
        "production_role_action_mappings_preflighted": sum(len(v) for v in preflight.get("production_action_labels_checked", {}).values()),
        "rendered_sample_frames": frame_records,
        "render_checkpoint": checkpoint_path.relative_to(ROOT).as_posix(),
        "render_contact_sheet": sheet_path.relative_to(ROOT).as_posix(),
        "test_blend": blend.relative_to(ROOT).as_posix(),
        "test_timeline": timeline.relative_to(ROOT).as_posix(),
        "limitations": [
            "Four representative frames rendered; this is not full-scene or all-shot playback.",
            "The renderer consumes Blender .blend objects/actions and does not import the four GLBs directly.",
            "Test-only role/action aliases and cast metadata were added to the fixture; production source files were not edited.",
            "The fixture image is a technical playback checkpoint and still requires owner review for framing, contact and visual quality.",
        ],
        "production_integration_status": "NOT_VERIFIED",
        "visual_status": "OWNER_REVIEW_REQUIRED",
    }
    report_path = fixture / "engine-playback-validation.json"
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    preflight["engine_playback"] = "TEST_FIXTURE_RENDERED"
    preflight["production_integration_status"] = "NOT_VERIFIED"
    preflight["engine_playback_validation"] = report_path.relative_to(ROOT).as_posix()
    preflight_path.write_text(json.dumps(preflight, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"ENGINE_COMPAT_FIXTURE status=TEST_FIXTURE_RENDERED frames={len(frame_records)} production_integration=NOT_VERIFIED")


if __name__ == "__main__":
    main()
