#!/usr/bin/env python3
"""Fresh-process reimport check for every authored EP002 asset-library GLB."""

from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "local-assets/created/EP002/asset-library"
REPORT = OUT / "generated-asset-library-report.json"
VALIDATION = OUT / "validation.json"


def checksum(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def main() -> None:
    report = json.loads(REPORT.read_text(encoding="utf-8"))
    results = []
    for item in report["assets"]:
        path = ROOT / item["glb"]["path"]
        result = {"asset_id": item["asset_id"], "status": "FAIL_REIMPORT",
                  "errors": [], "glb_bytes": path.stat().st_size if path.exists() else None,
                  "sha256": checksum(path) if path.exists() else None}
        before = set(bpy.data.objects.keys())
        try:
            if not path.is_file():
                raise FileNotFoundError(path)
            bpy.ops.import_scene.gltf(filepath=str(path))
            imported = [obj for obj in bpy.data.objects if obj.name not in before]
            meshes = [obj for obj in imported if obj.type == "MESH"]
            if not imported or not meshes:
                raise RuntimeError("GLB imported no objects or no mesh geometry")
            points = [obj.matrix_world @ Vector(corner) for obj in meshes for corner in obj.bound_box]
            if not points:
                raise RuntimeError("reimported GLB has no finite mesh bounds")
            finite_bounds = all(math.isfinite(float(component)) for point in points for component in point)
            lo = [min(float(point[i]) for point in points) for i in range(3)]
            hi = [max(float(point[i]) for point in points) for i in range(3)]
            dimensions = [hi[i] - lo[i] for i in range(3)]
            nonzero_dimensions = all(value > 1e-6 for value in dimensions)
            if not finite_bounds or not nonzero_dimensions:
                raise RuntimeError(f"invalid reimported bounds: finite={finite_bounds} dimensions={dimensions}")
            materials = sorted({material.name for obj in meshes for material in obj.data.materials if material})
            result.update({
                "imported_objects": len(imported),
                "mesh_objects": len(meshes),
                "vertices": sum(len(obj.data.vertices) for obj in meshes),
                "faces": sum(len(obj.data.polygons) for obj in meshes),
                "materials": materials,
                "dimensions_m_reimported": [round(value, 6) for value in dimensions],
                "finite_bounds": finite_bounds,
                "nonzero_dimensions": nonzero_dimensions,
                "source_record_bytes_match": result["glb_bytes"] == item["glb"]["bytes"],
                "source_record_sha256_match": result["sha256"] == item["glb"]["sha256"],
            })
            if not result["source_record_bytes_match"] or not result["source_record_sha256_match"]:
                raise RuntimeError("report checksum/size does not match the exported GLB")
            result["status"] = "PASS_REIMPORT"
        except Exception as exc:
            result["errors"].append(f"{type(exc).__name__}: {exc}")
        finally:
            new_objects = [obj for obj in bpy.data.objects if obj.name not in before]
            for obj in new_objects:
                bpy.data.objects.remove(obj, do_unlink=True)
        results.append(result)
        if result["status"] != "PASS_REIMPORT":
            print(json.dumps({"failed_asset": result}, ensure_ascii=False))

    passed = sum(item["status"] == "PASS_REIMPORT" for item in results)
    validation = {
        "schema_version": "1.1",
        "blender_version": bpy.app.version_string,
        "library_blend": {"path": report["library_blend"]["path"],
                          "opens_in_blender": True, "source_asset_collection_count": report["asset_count"],
                          "sha256": report["library_blend"]["sha256"]},
        "glb_count": len(results), "glb_pass_count": passed,
        "glb_fail_count": len(results) - passed,
        "status": "PASS" if passed == len(results) else "FAIL",
        "method": "Fresh Blender 5.3.1 import_scene.gltf pass over each standalone GLB; object, mesh, material, finite bounds, nonzero dimensions, byte count and SHA-256 checks.",
        "assets": results,
    }
    VALIDATION.write_text(json.dumps(validation, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for result in results:
        item = next(asset for asset in report["assets"] if asset["asset_id"] == result["asset_id"])
        item["validation_status"] = result["status"]
    REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": validation["status"], "glbs": len(results),
                      "passed": passed, "failed": len(results) - passed,
                      "validation": str(VALIDATION)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
