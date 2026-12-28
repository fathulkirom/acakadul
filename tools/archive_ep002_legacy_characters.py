#!/usr/bin/env python3
"""Move superseded EP002 character generations into a checksummed local archive."""

from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CREATED = ROOT / "local-assets/created/EP002"
ARCHIVE_REL = Path("local-assets/archive/EP002/legacy-characters-20261229")
ARCHIVE = ROOT / ARCHIVE_REL
MANIFEST = ROOT / "assets/shorts-ep002/LEGACY_CHARACTER_ARCHIVE.json"

SOURCES = [
    "characters",
    "characters-v02",
    "characters-v03",
    "characters-v04",
    "character-sheet.png",
    "character-refinement-v01.json",
    "contact-mpfb-test-v01",
    "contact-mpfb-test-v02",
    "contact-mpfb-test-v03",
    "contact-mpfb-test-v04",
    "grip-probe",
    "phone-insert-test-v05",
    "phone-insert-test-v06",
]


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def relative(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


def main() -> int:
    branch = subprocess.run(
        ["git", "branch", "--show-current"], cwd=ROOT, check=True,
        capture_output=True, text=True,
    ).stdout.strip()
    missing = [name for name in SOURCES if not (CREATED / name).exists()]
    if missing:
        raise SystemExit("Missing expected legacy paths: " + ", ".join(missing))
    if ARCHIVE.exists() or MANIFEST.exists():
        raise SystemExit(f"Archive destination or manifest already exists: {ARCHIVE_REL}")

    records = []
    for name in SOURCES:
        source = CREATED / name
        files = [source] if source.is_file() else sorted(p for p in source.rglob("*") if p.is_file())
        for path in files:
            records.append({
                "source_path": relative(path),
                "archive_path": (ARCHIVE_REL / name / path.relative_to(source)).as_posix()
                    if source.is_dir() else (ARCHIVE_REL / name).as_posix(),
                "bytes": path.stat().st_size,
                "sha256": sha256(path),
            })

    ARCHIVE.mkdir(parents=True)
    for name in SOURCES:
        source = CREATED / name
        destination = ARCHIVE / name
        shutil.move(str(source), str(destination))

    for record in records:
        path = ROOT / record["archive_path"]
        if not path.is_file() or path.stat().st_size != record["bytes"] or sha256(path) != record["sha256"]:
            raise SystemExit(f"Post-move verification failed: {record['archive_path']}")

    manifest = {
        "schema_version": "1.0",
        "archived_at_utc": datetime.now(timezone.utc).isoformat(),
        "branch": branch,
        "archive_root": ARCHIVE_REL.as_posix(),
        "reason": "Owner replaced EP002 stylized-human characters with a volumetric 3D cinematic stickman direction; prior work is retained for reference and recovery.",
        "source_sets": SOURCES,
        "file_count": len(records),
        "total_bytes": sum(record["bytes"] for record in records),
        "files": records,
    }
    MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "archive_root": ARCHIVE_REL.as_posix(),
        "manifest": relative(MANIFEST),
        "file_count": len(records),
        "total_bytes": manifest["total_bytes"],
        "verified": True,
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
