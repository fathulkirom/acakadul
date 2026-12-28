"""Probe EP002's existing and sourced narration, ambience and Foley files.

This records media integrity only. It does not generate or alter audio.
"""
from __future__ import annotations

import hashlib
import json
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
AUDIO_DIR = ROOT / "local-assets/audio/ep002"
OUT_DIR = ROOT / "local-assets/collected/EP002/contact-sheets/audio"
OUT_DIR.mkdir(parents=True, exist_ok=True)
REPORT = ROOT / "local-assets/collected/EP002/source-assets/audio-validation.json"
SOURCE_LEDGER = ROOT / "assets/shorts-ep002/audio-source-ledger.json"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


files = sorted(
    [*AUDIO_DIR.glob("*.wav"), *AUDIO_DIR.glob("*.mp3"), *AUDIO_DIR.glob("narration/*.wav")]
)
records = []
for path in files:
    probe = subprocess.check_output(
        [
            "ffprobe", "-v", "error", "-show_entries",
            "format=duration,format_name,size", "-show_entries",
            "stream=codec_name,sample_rate,channels", "-of", "json", str(path),
        ],
        text=True,
    )
    decoded = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(path), "-f", "null", "-"],
        capture_output=True,
        text=True,
    )
    data = json.loads(probe)
    duration = float(data["format"]["duration"])
    record = {
        "path": str(path.relative_to(ROOT)),
        "bytes": path.stat().st_size,
        "sha256": sha256_file(path),
        "format": data["format"].get("format_name"),
        "duration_seconds": round(duration, 6),
        "streams": data.get("streams", []),
        "decode_status": "PASS" if decoded.returncode == 0 else "FAIL",
        "decode_stderr": decoded.stderr.strip() or None,
        "provenance": "Existing project-local audio; per-file creator/license evidence not present in the audio folder.",
        "redistribution": "not verified; excluded from the CC0 asset bundle",
        "status": "REUSE",
        "license_status": "BLOCKED for redistribution: per-file creator/license evidence not present",
    }
    records.append(record)

    # The 10 final mixed sound cues and the existing narration are the review set.
    if path.name.endswith("-mix.wav") or path.name == "EP002_narration_short_v01.wav":
        waveform = OUT_DIR / (path.stem + "-waveform.png")
        subprocess.run(
            [
                "ffmpeg", "-y", "-v", "error", "-i", str(path), "-filter_complex",
                "aformat=channel_layouts=mono,showwavespic=s=1360x84:colors=2E6D79",
                "-frames:v", "1", str(waveform),
            ],
            check=True,
        )
        record["waveform_preview"] = str(waveform.relative_to(ROOT))

# Sourced files are tracked in a small, committed rights ledger. Their media
# stays in ignored local storage because Pixabay prohibits standalone resale or
# redistribution of the source files.
ledger = json.loads(SOURCE_LEDGER.read_text())
for source in [*ledger["assets"], *ledger.get("derivatives", [])]:
    path = ROOT / source["path"]
    if not path.is_file():
        records.append({
            "path": source["path"],
            "status": "BLOCKED",
            "bytes": 0,
            "decode_status": "FAIL",
            "decode_stderr": "Source file is missing from local storage.",
            "source_url": source["source_url"],
            "creator": source["creator"],
            "license": source["license"],
        })
        continue

    probe = subprocess.check_output(
        [
            "ffprobe", "-v", "error", "-show_entries",
            "format=duration,format_name,size", "-show_entries",
            "stream=codec_name,sample_rate,channels", "-of", "json", str(path),
        ],
        text=True,
    )
    decoded = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(path), "-f", "null", "-"],
        capture_output=True,
        text=True,
    )
    data = json.loads(probe)
    record = {
        **source,
        "format": data["format"].get("format_name"),
        "duration_seconds": round(float(data["format"]["duration"]), 6),
        "streams": data.get("streams", []),
        "decode_status": "PASS" if decoded.returncode == 0 else "FAIL",
        "decode_stderr": decoded.stderr.strip() or None,
        "status": source.get("status", "DOWNLOADED") if decoded.returncode == 0 else "BLOCKED",
    }
    waveform = OUT_DIR / (path.stem + "-waveform.png")
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error", "-i", str(path), "-filter_complex",
            "aformat=channel_layouts=mono,showwavespic=s=1360x84:colors=2E6D79",
            "-frames:v", "1", str(waveform),
        ],
        check=True,
    )
    record["waveform_preview"] = str(waveform.relative_to(ROOT))
    records.append(record)

review_records = [r for r in records if "waveform_preview" in r]
font = ImageFont.load_default(size=22)
row_h = 120
sheet = Image.new("RGB", (1600, 100 + row_h * len(review_records)), (245, 245, 241))
draw = ImageDraw.Draw(sheet)
draw.text((36, 24), "ACAKADUL EP002 — existing audio review", fill=(25, 31, 34), font=font)
for index, record in enumerate(review_records):
    y = 78 + index * row_h
    label = Path(record["path"]).name
    if label == "EP002_narration_short_v01.wav":
        label = "Narration / " + label
    else:
        label = "Sound cue / " + label
    draw.text((36, y), f"{record.get('status', 'REUSE')} / {label}  |  {record['duration_seconds']:.2f}s", fill=(35, 42, 45), font=font)
    wave = Image.open(ROOT / record["waveform_preview"]).convert("RGB")
    sheet.paste(wave, (36, y + 28))
sheet_path = OUT_DIR / "audio-waveforms.png"
sheet.save(sheet_path)

payload = {
    "schema_version": "1.0",
    "scope": "existing local audio and three sourced sound candidates; no audio generated",
    "files_checked": len(records),
    "valid_files": sum(r["decode_status"] == "PASS" for r in records),
    "total_bytes": sum(r["bytes"] for r in records),
    "contact_sheet": str(sheet_path.relative_to(ROOT)),
    "records": records,
}
REPORT.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n")
print(json.dumps({
    "files_checked": payload["files_checked"],
    "valid_files": payload["valid_files"],
    "total_bytes": payload["total_bytes"],
    "contact_sheet": payload["contact_sheet"],
    "report": str(REPORT.relative_to(ROOT)),
}, indent=2))
