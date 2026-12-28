#!/usr/bin/env python3
"""Assemble Blender checkpoint renders into reviewable local contact sheets."""

from __future__ import annotations

import sys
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

    action_names = ["stand", "walk", "sit", "lie_down", "hold_phone", "carry_box", "open_parcel",
                    "handoff_transaction", "open_door", "kitchen_activity", "look_left", "look_right", "surprised", "concerned"]
    action_labels = ["Stand", "Walk", "Sit", "Lie down", "Hold phone", "Carry box", "Open parcel",
                     "Handoff", "Open door", "Kitchen", "Gaze left", "Gaze right", "Surprised", "Concerned"]
    master_actions_dir = base / "master_actions"
    if "suami" in roles and all((master_actions_dir / f"{name}.png").is_file() for name in action_names):
        action_paths = [master_actions_dir / f"{name}.png" for name in action_names]
        sheet(action_paths, action_labels, master_actions_dir / "contact-sheet.png", 4, (220, 330))
        action_count = len(action_paths)
    else:
        action_count = 0
    if "--motion" in argv:
        motion_dir = base / "motion"
        sequence_dirs = sorted(path for path in motion_dir.iterdir() if path.is_dir()) if motion_dir.is_dir() else []
        for folder in sequence_dirs:
            sequence = folder.name
            paths = sorted(folder.glob("frame_*.png"))
            if paths:
                labels = [path.stem.replace("frame_", "Frame ") for path in paths]
                sheet(paths, labels, motion_dir / f"{sequence}-contact-sheet.png", 3, (220, 330))
    print(f"STICKMAN_CONTACT_SHEETS_CREATED roles={len(roles)} action_poses={action_count}")


if __name__ == "__main__":
    main()
