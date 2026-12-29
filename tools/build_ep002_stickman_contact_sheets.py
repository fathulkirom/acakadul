#!/usr/bin/env python3
"""Assemble Blender checkpoint renders into reviewable local contact sheets."""

from __future__ import annotations

import sys
import hashlib
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "local-assets/created/EP002/stickman-v01/checkpoints"


def font(size):
    for candidate in ("/System/Library/Fonts/Supplemental/Arial.ttf", "/Library/Fonts/Arial.ttf"):
        if Path(candidate).is_file():
            return ImageFont.truetype(candidate, size)
    return ImageFont.load_default()


def sheet(paths, labels, output, columns, tile_size):
    tile_w, tile_h = tile_size
    label_h, gap, margin = 36, 14, 18
    rows = (len(paths) + columns - 1) // columns
    canvas = Image.new("RGB", (margin * 2 + columns * tile_w + (columns - 1) * gap,
                                margin * 2 + rows * (tile_h + label_h) + (rows - 1) * gap),
                       (29, 34, 39))
    draw = ImageDraw.Draw(canvas)
    for index, (path, label) in enumerate(zip(paths, labels)):
        row, col = divmod(index, columns)
        x = margin + col * (tile_w + gap)
        y = margin + row * (tile_h + label_h + gap)
        im = Image.open(path).convert("RGB")
        im.thumbnail((tile_w, tile_h), Image.Resampling.LANCZOS)
        canvas.paste(im, (x + (tile_w - im.width) // 2, y + (tile_h - im.height) // 2))
        draw.text((x + 6, y + tile_h + 6), label, fill=(242, 238, 228), font=font(19))
    canvas.save(output, quality=92)


def file_record(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return {"path": path.relative_to(ROOT).as_posix(), "bytes": path.stat().st_size,
            "sha256": digest.hexdigest()}


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    base = Path(argv[0]).expanduser().resolve() / "checkpoints" if argv else BASE
    roles = ["suami", "istri", "kurir", "penjaga_warung"]
    if "--roles" in argv:
        index = argv.index("--roles")
        roles = [role.strip().lower() for role in argv[index + 1].split(",") if role.strip()]
    views = ["front", "side", "back", "face_closeup", "face_surprised", "gaze_left", "pose_test_phone_grip"]
    labels = ["Front", "Side", "Back", "Face close-up", "Surprised", "Gaze left", "Hold phone"]
    for role in roles:
        folder = base / role
        paths = [folder / f"{name}.png" for name in views]
        if not all(path.is_file() for path in paths):
            raise SystemExit(f"Missing checkpoint for {role}")
        sheet(paths, labels, folder / "contact-sheet.png", 3, (220, 330))

    roster_paths = [base / role / "front.png" for role in roles]
    sheet(roster_paths, [role.replace("_", " ").title() for role in roles],
          base / "roster-contact-sheet.png", min(4, len(roles)), (260, 390))

    action_names = ["stand", "walk", "sit", "lie_down", "hold_phone", "carry_box", "open_parcel",
                    "handoff_transaction", "open_door", "kitchen_activity", "look_left", "look_right", "surprised", "concerned"]
    action_labels = ["Stand", "Walk", "Sit", "Lie down", "Hold phone", "Carry box", "Open parcel",
                     "Handoff", "Open door", "Kitchen", "Gaze left", "Gaze right", "Surprised", "Concerned"]
    action_count = 0
    motion_sheet_count = 0
    for role in roles:
        folder = base / role
        action_dir = folder / "actions"
        if all((action_dir / f"{name}.png").is_file() for name in action_names):
            action_paths = [action_dir / f"{name}.png" for name in action_names]
            sheet(action_paths, action_labels, folder / "action-contact-sheet.png", 4, (220, 330))
            action_count += len(action_paths)
        expression_dir = folder / "expressions"
        expression_order = ["neutral", "happy", "confused", "surprised", "annoyed",
                            "embarrassed", "proud", "suspicious", "blink"]
        expression_paths = [expression_dir / f"{name}.png" for name in expression_order]
        if all(path.is_file() for path in expression_paths):
            expression_labels = [name.title() for name in expression_order]
            sheet(expression_paths, expression_labels, folder / "expression-contact-sheet.png", 3, (260, 260))
        joint_dir = folder / "joint-closeups"
        joint_paths = sorted(joint_dir.glob("*.png")) if joint_dir.is_dir() else []
        if joint_paths:
            sheet(joint_paths, [p.stem.replace("_", " ").title() for p in joint_paths],
                  folder / "joint-closeup-contact-sheet.png", 4, (210, 210))
    if "--motion" in argv:
        for role in roles:
            motion_dir = base / role / "motion"
            sequence_dirs = sorted(path for path in motion_dir.iterdir() if path.is_dir()) if motion_dir.is_dir() else []
            motion_sheet_count += sum(1 for path in motion_dir.glob("*.png") if path.is_file()) if motion_dir.is_dir() else 0
            for folder in sequence_dirs:
                sequence = folder.name
                paths = sorted(folder.glob("frame_*.png"))
                if paths:
                    labels = [path.stem.replace("frame_", "Frame ") for path in paths]
                    sheet(paths, labels, motion_dir / f"{sequence}-contact-sheet.png", 3, (220, 330))
                    motion_sheet_count += 1
    # Earlier local versions are retained as visual baselines. Each comparison
    # is generated without editing either generation's original renders.
    root = base.parent
    current_version = root.name.rsplit("-", 1)[-1].upper()
    if roles == ["suami", "istri", "kurir", "penjaga_warung"]:
        for version in ("v01", "v02"):
            old_root = root / f"stickman-master-{version}" / "checkpoints"
            if not old_root.is_dir():
                continue
            for role in roles:
                old_path = old_root / role / "front.png"
                new_path = base / role / "front.png"
                if old_path.is_file() and new_path.is_file():
                    output = base / role / f"before-after-{version}.png"
                    sheet([old_path, new_path], [f"{role.title()} {version.upper()}", f"{role.title()} {current_version}"],
                          output, 2, (300, 450))
                    if version == "v02":
                        sheet([old_path, new_path], [f"{role.title()} V02 before", f"{role.title()} {current_version} after"],
                              base / role / "before-after.png", 2, (300, 450))
        previous = root / "stickman-master-v07" / "checkpoints"
        for role in roles:
            old_path = previous / role / "front.png"
            new_path = base / role / "front.png"
            if old_path.is_file() and new_path.is_file():
                sheet([old_path, new_path], [f"{role.title()} V07 before", f"{role.title()} {current_version} after"],
                      base / role / "before-after-v07.png", 2, (300, 450))
        v10 = root.parent / "stickman-suami-v10" / "checkpoints" / "suami" / "contact-sheet.png"
        current_suami = base / "suami" / "contact-sheet.png"
        if v10.is_file() and current_suami.is_file():
            sheet([v10, current_suami], ["Suami V10 before", f"Suami {current_version} after"],
                  base / "suami" / "before-after-v10.png", 2, (300, 450))
    evidence_path = base.parent / "character-visual-evidence.json"
    if evidence_path.is_file():
        evidence = json.loads(evidence_path.read_text(encoding="utf-8"))
        for role in roles:
            folder = base / role
            entries = []
            candidates = [folder / name for name in (
                "front.png", "side.png", "back.png", "face_closeup.png", "face_surprised.png",
                "gaze_left.png", "pose_test_phone_grip.png", "contact-sheet.png",
                "action-contact-sheet.png", "expression-contact-sheet.png",
                "joint-closeup-contact-sheet.png", "before-after.png", "before-after-v01.png",
                "before-after-v02.png", "before-after-v07.png", "before-after-v10.png")]
            candidates += sorted((folder / "actions").glob("*.png"))
            candidates += sorted((folder / "expressions").glob("*.png"))
            candidates += sorted((folder / "joint-closeups").glob("*.png"))
            candidates += sorted((folder / "motion").glob("*.png"))
            candidates += [folder / "all-actions-preview.mp4"]
            for path in candidates:
                if path.is_file():
                    entries.append(file_record(path))
            evidence["characters"][role]["review_artifacts"] = entries
            evidence["characters"][role]["review_artifact_count"] = len(entries)
            evidence["characters"][role]["review_artifact_bytes"] = sum(item["bytes"] for item in entries)
        evidence_path.write_text(json.dumps(evidence, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"STICKMAN_CONTACT_SHEETS_CREATED roles={len(roles)} action_poses={action_count} motion_sheets={motion_sheet_count}")


if __name__ == "__main__":
    main()
