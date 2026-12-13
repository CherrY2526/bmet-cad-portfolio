"""Rebuild and verify every STEP and binary STL in the portfolio."""
from collections import Counter
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import struct

import cadquery as cq

ROOT = Path(__file__).resolve().parent

def load_parts(path):
    spec = importlib.util.spec_from_file_location("portfolio_model", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.parts()

def verify_stl(path):
    raw = path.read_bytes()
    count, = struct.unpack_from("<I", raw, 80)
    assert count > 0 and len(raw) == 84 + count * 50, path
    edges = Counter()
    orientation = Counter()
    signed_volume = 0
    for face in struct.iter_unpack("<12fH", raw[84:]):
        a,b,c = [tuple(round(x, 5) for x in face[i:i+3]) for i in (3,6,9)]
        assert len({a,b,c}) == 3 and all(math.isfinite(x) for p in (a,b,c) for x in p), path
        for v,w in ((a,b),(b,c),(c,a)):
            edge = tuple(sorted((v,w)))
            edges[edge] += 1
            orientation[edge] += 1 if v < w else -1
        signed_volume += (a[0]*(b[1]*c[2]-b[2]*c[1])
                         + a[1]*(b[2]*c[0]-b[0]*c[2])
                         + a[2]*(b[0]*c[1]-b[1]*c[0])) / 6
    assert set(edges.values()) == {2} and not any(orientation.values()), f"Non-manifold mesh: {path}"
    assert signed_volume > 0, f"Incorrect orientation: {path}"
    return count, signed_volume

def check_solid(obj, label):
    assert len(obj.Solids()) == 1 and obj.isValid() and obj.Volume() > 0, label
    return obj.Volume()

def main():
    rows = []
    for path in sorted(ROOT.glob("[0-9][0-9]-*/model.py")):
        for stem, resulting_part in load_parts(path).items():
            shape = resulting_part.val()
            volume = check_solid(shape, stem)
            box = shape.BoundingBox()
            step,stl = [path.parent / f"{stem}.{ext}" for ext in ("step","stl")]
            cq.exporters.export(shape, str(step))
            cq.exporters.export(shape, str(stl), tolerance=0.06, angularTolerance=0.1)
            imported = cq.importers.importStep(str(step)).val()
            imported_volume = check_solid(imported, step)
            assert math.isclose(volume,imported_volume,rel_tol=1e-7), step
            triangles, mesh_volume = verify_stl(stl)
            assert math.isclose(volume,mesh_volume,rel_tol=0.005), stl
            rows.append(dict(part=stem, envelope_mm=[round(v,3) for v in (box.xlen,box.ylen,box.zlen)],
                             solid_volume_mm3=round(volume,3), stl_triangles=triangles, 
                             step_reimport_valid=True, stl_closed_and_oriented=True))
            print(f"OK: {stem} | {triangles} triangles")
    assert len(rows) == 6
    (ROOT / "geometry-checks.json").write_text(json.dumps(rows,indent=2)+"\n")
if __name__ == "__main__":
    main()
