#!/usr/bin/env python3
"""Build per-character contact sheets sampling the start, middle and end of each motion clip."""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
ROLES = ["suami", "istri", "kurir", "penjaga_warung"]
TILE_SIZE = (224, 336)
LABEL_HEIGHT = 30
GAP = 10
MARGIN = 16
FONT_PATHS = ["/System/Library/Fonts/Supplemental/Arial.ttf", "/Library/Fonts/Arial.ttf"]


def args() -> Path:
    values = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if not values:
        raise SystemExit("Usage: python build_ep002_stickman_motion_review_sheets.py -- <candidate-dir>")
    return Path(values[0]).expanduser().resolve()


def font(size: int):
    for candidate in FONT_PATHS:
        if Path(candidate).is_file():
            return ImageFont.truetype(candidate, size)
    return ImageFont.load_default()


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def add_record(evidence: dict, role: str, path: Path) -> None:
    record = {"path": path.relative_to(ROOT).as_posix(), "bytes": path.stat().st_size,
              "sha256": sha256(path)}
    role_evidence = evidence["characters"][role]
    role_evidence["motion_interval_sheet"] = record["path"]
    artifacts = [item for item in role_evidence.get("review_artifacts", [])
                 if item.get("path") != record["path"]]
    artifacts.append(record)
    role_evidence["review_artifacts"] = artifacts
    role_evidence["review_artifact_count"] = len(artifacts)
    role_evidence["review_artifact_bytes"] = sum(item.get("bytes", 0) for item in artifacts)


def samples_for(role_evidence: dict) -> list[dict]:
    samples = []
    for segment in role_evidence["video_segments"]:
        start, end = segment["preview_frames"]
        if end - start < 11:
            continue
        frames = [start, (start + end) // 2, end]
        samples.append({"action": segment["action"], "preview_frames": frames,
                        "zero_based_frames": [frame - 1 for frame in frames]})
    return samples


def main() -> None:
    candidate = args()
    evidence_path = candidate / "character-visual-evidence.json"
    evidence = json.loads(evidence_path.read_text(encoding="utf-8"))
    for role in ROLES:
        role_evidence = evidence["characters"][role]
        video = ROOT / role_evidence["all_actions_preview"]
        segments = samples_for(role_evidence)
        if not video.is_file() or not segments:
            raise SystemExit(f"missing video or motion samples for {role}: {video}")
        indexes = sorted({frame for segment in segments for frame in segment["zero_based_frames"]})
        output_dir = candidate / "checkpoints" / role / "motion"
        output_dir.mkdir(parents=True, exist_ok=True)
        output_path = output_dir / "action-interval-start-middle-end.png"
        filter_expr = "+".join(f"eq(n,{frame})" for frame in indexes)
        with tempfile.TemporaryDirectory(prefix=f"ep002-{role}-") as temp:
            pattern = str(Path(temp) / "sample_%03d.png")
            subprocess.run([
                "ffmpeg", "-v", "error", "-i", str(video), "-vf", f"select='{filter_expr}'",
                "-vsync", "0", "-frames:v", str(len(indexes)), pattern,
            ], check=True)
            images = {}
            for index, frame in enumerate(indexes):
                path = Path(temp) / f"sample_{index + 1:03d}.png"
                if not path.is_file():
                    raise SystemExit(f"ffmpeg did not extract frame {frame} for {role}")
                images[frame] = Image.open(path).convert("RGB")

            tile_w, tile_h = TILE_SIZE
            columns = 3
            rows = len(segments)
            row_height = tile_h + LABEL_HEIGHT + 24
            canvas = Image.new(
                "RGB",
                (MARGIN * 2 + columns * tile_w + (columns - 1) * GAP,
                 MARGIN * 2 + rows * row_height + (rows - 1) * GAP),
                (29, 34, 39),
            )
            draw = ImageDraw.Draw(canvas)
            labels = ("Start", "Middle", "End")
            for row, segment in enumerate(segments):
                y = MARGIN + row * (row_height + GAP)
                draw.text((MARGIN, y), segment["action"], fill=(246, 241, 228), font=font(20))
                for column, frame in enumerate(segment["zero_based_frames"]):
                    x = MARGIN + column * (tile_w + GAP)
                    image = images[frame]
                    image.thumbnail(TILE_SIZE, Image.Resampling.LANCZOS)
                    canvas.paste(image, (x + (tile_w - image.width) // 2,
                                         y + 26 + (tile_h - image.height) // 2))
                    draw.text((x + 6, y + tile_h + 28),
                              f"{labels[column]} · frame {frame + 1}",
                              fill=(230, 229, 221), font=font(15))
            canvas.save(output_path, format="PNG", optimize=True)
        add_record(evidence, role, output_path)
        print(f"MOTION_REVIEW_SHEET role={role} clips={len(segments)} samples={len(indexes)} path={output_path}")
    evidence["motion_interval_sampling"] = {
        "description": "start, middle and end of every multi-frame performance clip",
        "single_frame_actions": "covered by pose/expression contact sheets",
        "sampled_clips_per_role": len(samples_for(evidence["characters"][ROLES[0]])),
    }
    evidence_path.write_text(json.dumps(evidence, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
