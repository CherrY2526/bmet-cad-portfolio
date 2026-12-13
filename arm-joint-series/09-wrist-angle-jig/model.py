"""Wrist-angle jig: two-piece one-plane demonstrator for dummy links only.

CadQuery, millimeters. Run this file to export individual parts in their assembled reference pose
(STEP and STL) next to the source. Do not use on a person.
"""
from collections import Counter
from math import cos, isclose, radians, sin
from pathlib import Path
import json
import math
import struct

import cadquery as cq

BOARD_X, BOARD_Y, BOARD_T, CORNER_R = 80.0, 84.0, 5.0, 3.0
PIVOT_X, PIVOT_Y = -25.0, 0.0
PIN_D, PIN_H = 6.0, 4.6
ARM_HOLE, ARM_T, HUB_R, ARM_W, POINTER_R = 6.6, 4.0, 8.0, 10.0, 39.5
TICK_ANGLES = (-45, -30, -15, 0, 15, 30, 45)
TICK_OUTER_R, TICK_DEPTH = 52.0, 0.9
SHOW_ANGLE = 30
ROT_AXIS = (0, 0, 1)

def cylinder(d, h, z=0):
    return cq.Workplane("XY", origin=(0, 0, z)).circle(d / 2).extrude(h)

def blank():
    return (cq.Workplane("XY").box(BOARD_X, BOARD_Y, BOARD_T,
                                  centered=(True,True,False))
            .edges("|Z").fillet(CORNER_R))

def rot_translate(pointer, angle, z=BOARD_T):
    return pointer.rotate((0, 0, 0), ROT_AXIS, angle).translate((PIVOT_X, PIVOT_Y, z))

def tick_geometry(angle):
    """Reference widths are tangential, not angular tolerance values."""
    return (41.0, 1.6) if angle in (-45, 0, 45) else (44.0, 1.15)

def board():
    part = blank().union(cylinder(PIN_D, PIN_H, BOARD_T).translate((PIVOT_X,PIVOT_Y,0)))
    for angle in TICK_ANGLES:
        start, w = tick_geometry(angle)
        mid = (TICK_OUTER_R + start) / 2
        pocket = (cq.Workplane("XY", origin=(mid,0,0))
                  .box(TICK_OUTER_R - start, w, TICK_DEPTH + 0.1,
                       centered=(True,True,False)))
        part = part.cut(rot_translate(pocket, angle, BOARD_T - TICK_DEPTH))
    return part

def pointer_block():
    return cylinder(2*HUB_R, ARM_T).union(
        cq.Workplane("XY").polyline([(0,-ARM_W/2),(POINTER_R-7,-ARM_W/2),
                                    (POINTER_R,0),(POINTER_R-7,ARM_W/2),(0,ARM_W/2)])
        .close().extrude(ARM_T))

def pointer():
    return pointer_block().cut(cylinder(ARM_HOLE, ARM_T+2, -1))

def parts():
    return {"wrist-reference-base": board(), "wrist-dummy-pointer": pointer()}

def assembly_parts(angle=SHOW_ANGLE):
    return {"wrist-reference-base": board(), "wrist-dummy-pointer": rot_translate(pointer(), angle)}

def blockout_parts(angle=SHOW_ANGLE):
    return {"base blank": blank(), "pointer blank": rot_translate(pointer_block(), angle)}

def solid(shape):
    assert shape.isValid() and len(shape.Solids()) == 1 and shape.Volume() > 0
    return shape.Volume()

def verify_mesh(path, volume):
    raw = path.read_bytes()
    n, = struct.unpack_from("<I", raw, 80)
    assert n and len(raw) == 84 + 50 * n
    oriented, edges = Counter(), Counter()
    vol = 0
    for row in struct.iter_unpack("<12fH", raw[84:]):
        a,b,c = [tuple(round(v, 5) for v in row[i:i+3]) for i in (3,6,9)]
        assert len({a,b,c}) == 3
        for u,v in ((a,b),(b,c),(c,a)):
            e=tuple(sorted((u,v)))
            edges[e]+=1
            oriented[e]+=1 if u<v else -1
        vol += (a[0]*(b[1]*c[2]-b[2]*c[1]) + a[1]*(b[2]*c[0]-b[0]*c[2]) + a[2]*(b[0]*c[1]-b[1]*c[0]))/6
    assert set(edges.values()) == {2} and not any(oriented.values())
    assert vol > 0 and isclose(volume, vol, rel_tol=.005)
    return n

def main():
    folder = Path(__file__).resolve().parent
    rows = []
    b = board().val()
    a = pointer()
    samples = []
    for angle in TICK_ANGLES:
        placed = rot_translate(a, angle).val()
        overlap = sum(s.Volume() for s in b.intersect(placed).Solids())
        assert overlap < 1e-6
        bb = placed.BoundingBox()
        assert -BOARD_X/2 < bb.xmin < bb.xmax < BOARD_X/2
        assert -BOARD_Y/2 < bb.ymin < bb.ymax < BOARD_Y/2
        r = (tick_geometry(angle)[0] + TICK_OUTER_R) / 2
        u,v = (cos(radians(angle)),sin(radians(angle)))
        assert not b.isInside(cq.Vector(PIVOT_X + r*u,PIVOT_Y + r*v, BOARD_T-TICK_DEPTH/2))
        assert b.isInside(cq.Vector(PIVOT_X + r*u,PIVOT_Y + r*v, BOARD_T-TICK_DEPTH-0.2))
        samples.append(dict(angle_deg=angle, solid_overlap_mm3=round(overlap,9), tick_void_verified=True))
    for stem,obj in assembly_parts().items():
        s = obj.val()
        vol = solid(s)
        bb = s.BoundingBox()
        step, stl = (folder/f"{stem}.{ext}" for ext in ("step","stl"))
        cq.exporters.export(s, str(step))
        cq.exporters.export(s, str(stl), tolerance=.06, angularTolerance=.1)
        assert isclose(vol, solid(cq.importers.importStep(str(step)).val()), rel_tol=1e-7)
        rows.append(dict(part=stem, envelope_mm=[round(v,3) for v in (bb.xlen,bb.ylen,bb.zlen)],
                         stl_triangles=verify_mesh(stl,vol), solid_volume_mm3=round(vol,3),
                         step_reimport_valid=True, stl_closed_and_oriented=True))
    (folder/"geometry-checks.json").write_text(json.dumps(
        {"parts":rows,"assembly_pose_checks":samples,"pin_nominal_diametral_clearance_mm":round(ARM_HOLE-PIN_D,2),
         "scope":"Digital shape checks only; no physical accuracy, retention or wear measurements."},indent=2)+"\n")

if __name__=="__main__":
    main()
