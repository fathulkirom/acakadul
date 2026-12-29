#!/usr/bin/env python3
"""Build a local V14-to-V15 joint defect comparison sheet."""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
JOINTS = ["shoulder_left", "elbow_left", "knee_left"]
SIZE = 420


def font(size: int):
    for path in ("/System/Library/Fonts/Supplemental/Arial.ttf", "/Library/Fonts/Arial.ttf"):
        if Path(path).is_file():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def main():
    values = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if len(values) != 2:
        raise SystemExit("Usage: python build_ep002_stickman_joint_comparison.py -- <V14-dir> <V15-dir>")
    previous, current = (Path(value).expanduser().resolve() for value in values)
    previous_version = previous.name.rsplit("-", 1)[-1].upper()
    current_version = current.name.rsplit("-", 1)[-1].upper()
    output = current / f"checkpoints/suami/before-after-{previous_version.lower()}.png"
    margin, header, gap, row_gap = 24, 110, 16, 14
    canvas = Image.new("RGB", (margin * 2 + SIZE * 2 + gap, header + 3 * (SIZE + 48) + row_gap * 2 + margin), "#1d2227")
    draw = ImageDraw.Draw(canvas)
    draw.text((margin, 18), f"Joint surface repair · {previous_version} → {current_version}", font=font(29), fill="#f4f0e7")
    draw.text((margin + 72, 54), f"{previous_version} · separate joint shells", font=font(19), fill="#dedbd2")
    draw.text((margin + SIZE + gap + 72, 54), f"{current_version} · remeshed joints", font=font(19), fill="#dedbd2")
    for index, joint in enumerate(JOINTS):
        y = header + index * (SIZE + 48 + row_gap)
        draw.text((margin, y - 24), joint.replace("_", " ").title(), font=font(18), fill="#f4f0e7")
        for column, candidate in enumerate((previous, current)):
            source = candidate / "checkpoints/suami/joint-closeups" / f"{joint}.png"
            if not source.is_file():
                raise SystemExit(f"Missing comparison input: {source}")
            with Image.open(source) as image:
                image = image.convert("RGB")
                image.thumbnail((SIZE, SIZE), Image.Resampling.LANCZOS)
                x = margin + column * (SIZE + gap) + (SIZE - image.width) // 2
                canvas.paste(image, (x, y))
    output.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(output, format="PNG", optimize=True)
    evidence_path = current / "character-visual-evidence.json"
    if evidence_path.is_file():
        evidence = json.loads(evidence_path.read_text(encoding="utf-8"))
        record = {"path": output.relative_to(ROOT).as_posix(), "bytes": output.stat().st_size,
                  "sha256": sha256(output)}
        evidence["before_after_joint_comparison"] = record
        character = evidence.get("characters", {}).get("suami")
        if character is not None:
            artifacts = [item for item in character.get("review_artifacts", [])
                         if item.get("path") != record["path"]]
            artifacts.append(record)
            character["review_artifacts"] = artifacts
            character["review_artifact_count"] = len(artifacts)
            character["review_artifact_bytes"] = sum(item.get("bytes", 0) for item in artifacts)
        evidence_path.write_text(json.dumps(evidence, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"JOINT_COMPARISON_CREATED versions={previous_version}->{current_version} path={output}")


if __name__ == "__main__":
    main()
