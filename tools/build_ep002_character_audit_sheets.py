#!/usr/bin/env python3
"""Assemble visual audit sheets from Blender-rendered EP002 stickman evidence.

Usage:
  python3 tools/build_ep002_character_audit_sheets.py <candidate-dir> [baseline-dir]
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
ROLES = ("suami", "istri", "kurir", "penjaga_warung")
EXPRESSIONS = ("neutral", "happy", "confused", "surprised", "annoyed", "embarrassed", "proud", "suspicious", "blink")
JOINTS = (
    "head_face", "neck_shoulders", "ear_left", "ear_right",
    "shoulder_left", "shoulder_right", "elbow_left", "elbow_right",
    "wrist_hand_left", "wrist_hand_right", "palm_fingers_left", "palm_fingers_right",
    "hip_pelvis", "knee_left", "knee_right", "ankle_foot_left", "ankle_foot_right",
    "foot_sole_left", "foot_sole_right",
)


def font(size: int) -> ImageFont.ImageFont:
    for path in ("/System/Library/Fonts/Supplemental/Arial.ttf", "/Library/Fonts/Arial.ttf"):
        if Path(path).is_file():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def sheet(entries: list[tuple[str, Path]], output: Path, columns: int, tile: tuple[int, int]) -> None:
    tw, th = tile
    gap, margin, label_h = 12, 16, 34
    rows = (len(entries) + columns - 1) // columns
    canvas = Image.new("RGB", (margin * 2 + columns * tw + (columns - 1) * gap,
                                margin * 2 + rows * (th + label_h) + (rows - 1) * gap),
                       (29, 34, 39))
    draw = ImageDraw.Draw(canvas)
    for index, (label, path) in enumerate(entries):
        row, col = divmod(index, columns)
        x = margin + col * (tw + gap)
        y = margin + row * (th + label_h + gap)
        im = Image.open(path).convert("RGB")
        im.thumbnail((tw, th), Image.Resampling.LANCZOS)
        canvas.paste(im, (x + (tw - im.width) // 2, y + (th - im.height) // 2))
        draw.text((x + 4, y + th + 5), label, fill=(242, 238, 228), font=font(17))
    output.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(output, optimize=True)


def rel(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


def main() -> None:
    args = sys.argv[1:]
    if not args:
        raise SystemExit(__doc__)
    candidate = Path(args[0]).expanduser().resolve()
    baseline = Path(args[1]).expanduser().resolve() if len(args) > 1 else None
    records = {}
    for role in ROLES:
        folder = candidate / "checkpoints" / role
        expression_entries = [(name.title(), folder / "expressions" / f"{name}.png") for name in EXPRESSIONS]
        joint_entries = [(name.replace("_", " ").title(), folder / "joint-closeups" / f"{name}.png") for name in JOINTS]
        for _label, path in expression_entries + joint_entries:
            if not path.is_file():
                raise FileNotFoundError(path)
        expression_sheet = folder / "expression-contact-sheet.png"
        joint_sheet = folder / "joint-closeup-contact-sheet.png"
        sheet(expression_entries, expression_sheet, 3, (240, 240))
        sheet(joint_entries, joint_sheet, 4, (220, 220))
        records[role] = {
            "expressions": {"path": rel(expression_sheet), "bytes": expression_sheet.stat().st_size, "sha256": digest(expression_sheet)},
            "joints": {"path": rel(joint_sheet), "bytes": joint_sheet.stat().st_size, "sha256": digest(joint_sheet)},
        }

    comparison_record = None
    if baseline is not None:
        entries = []
        baseline_label = baseline.name.replace("stickman-master-", "").upper()
        candidate_label = candidate.name.replace("stickman-master-", "").upper()
        for role in ROLES:
            for joint in ("shoulder_left", "elbow_left", "knee_left"):
                for version, root in ((baseline_label, baseline), (candidate_label, candidate)):
                    path = root / "checkpoints" / role / "joint-closeups" / f"{joint}.png"
                    if not path.is_file():
                        raise FileNotFoundError(path)
                    entries.append((f"{role.replace('_', ' ').title()} | {joint.replace('_', ' ').title()} | {version}", path))
        comparison = candidate / "checkpoints" / f"before-after-{baseline_label.lower()}-{candidate_label.lower()}.png"
        # Keep each role/joint pair in adjacent baseline/candidate columns.
        sheet(entries, comparison, 2, (280, 220))
        comparison_record = {"path": rel(comparison), "bytes": comparison.stat().st_size, "sha256": digest(comparison)}

    evidence_path = candidate / "character-visual-evidence.json"
    evidence = json.loads(evidence_path.read_text(encoding="utf-8"))
    evidence["contact_sheets"] = records
    evidence["before_after_joint_comparison"] = comparison_record
    evidence["owner_visual_review"] = "PENDING"
    evidence["production_ready"] = False
    evidence_path.write_text(json.dumps(evidence, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"CHARACTER_AUDIT_SHEETS_CREATED roles={len(records)} comparison={comparison_record['path'] if comparison_record else 'not-requested'}")


if __name__ == "__main__":
    main()
