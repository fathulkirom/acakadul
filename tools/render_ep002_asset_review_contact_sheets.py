#!/usr/bin/env python3
"""Refresh EP002 asset catalog sheets without regenerating the asset library."""

from __future__ import annotations

import json
import re
import sys
from collections import defaultdict
from pathlib import Path

import bpy

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from ep002_asset_review_sheet import render_asset_review_sheet
OUT = ROOT / "local-assets/created/EP002/asset-library"
LIBRARY = OUT / "ep002_modular_asset_library.blend"
REPORT = OUT / "generated-asset-library-report.json"


def slug(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")


def main():
    if not LIBRARY.is_file() or not REPORT.is_file():
        raise SystemExit("existing EP002 asset library or report is missing")
    bpy.ops.wm.open_mainfile(filepath=str(LIBRARY))
    data = json.loads(REPORT.read_text(encoding="utf-8"))

    # The source library is hidden in its own catalog scene; enable it in
    # memory so collection instances render in the new review scenes. The
    # source .blend is deliberately never saved by this tool.
    for collection in bpy.data.collections:
        if collection.name.startswith("EP002 ASSET LIBRARY") or collection.name in {
            item["asset_id"] for item in data.get("assets", [])
        }:
            collection.hide_render = False
            collection.hide_viewport = False

    grouped = defaultdict(list)
    for item in data.get("assets", []):
        collection = bpy.data.collections.get(item["asset_id"])
        if collection is None:
            raise RuntimeError(f"asset collection missing from library: {item['asset_id']}")
        grouped[item["group"]].append((item["asset_id"], item["name"], collection))

    rendered = []
    for group_name in sorted(grouped):
        entries = grouped[group_name]
        for start in range(0, len(entries), 20):
            page = start // 20 + 1
            page_entries = entries[start:start + 20]
            path = OUT / "contact-sheets" / f"{slug(group_name)}-{page:02d}.png"
            result = render_asset_review_sheet(group_name, page_entries, path)
            relative = path.relative_to(ROOT).as_posix()
            for item in data["assets"]:
                if item["asset_id"] in {entry[0] for entry in page_entries}:
                    item["contact_sheet"] = relative
            result["path"] = relative
            rendered.append(result)

    data["contact_sheet_layout_version"] = 2
    data["contact_sheet_review_layout"] = {
        "method": "content-fitted centered Blender collection-instance sheets",
        "pages": rendered,
        "asset_library_regenerated": False,
        "source_blend_saved": False,
    }
    REPORT.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "PASS_RENDERED", "pages": len(rendered),
                      "assets": sum(page["assets"] for page in rendered),
                      "source_blend_saved": False}, ensure_ascii=False))


if __name__ == "__main__":
    main()
