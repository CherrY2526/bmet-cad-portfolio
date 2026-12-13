"""Passive tabletop shoulder-inspired gimbal; units mm; not a wearable device.

Install the shared CadQuery requirements, then run python model.py to regenerate
the seven placed parts (four pin instances have identical nominal geometry).
The default pose is built about intersecting local X and Y axes.
"""
import itertools
import json
import math
from pathlib import Path
import struct
from collections import Counter

import cadquery as cq

BASE_X, BASE_Y, BASE_T = 90.0, 76.0, 7.0
BASE_BORE, BASE_X_PITCH, BASE_Y_PITCH = 4.5, 78.0, 62.0
PIVOT_Z = 39.0
YOKE_WALL, YOKE_INNER_X, YOKE_END_R = 8.0, 32.0, 12.0
RING_X, RING_Y, RING_T, RING_WALL = 62.0, 58.0, 8.0, 8.0
LINK_WIDTH, LINK_DEPTH, LINK_T = 12.0, 40.0, 12.0
LINK_STEM_X, LINK_STEM_Y = 11.0, 12.0
LINK_GRIP_X, LINK_GRIP_Y, LINK_GRIP_T, LINK_TOP = 18.0, 15.0, 6.0, 71.0
PIVOT_BORE, PIN_D, PIN_L, HEAD_D, HEAD_T = 5.4, 5.0, 14.0, 8.5, 3.0
ORIGIN = (0.0, 0.0, PIVOT_Z)

def box(dx, dy, dz, x=0, y=0, z=0):
    return cq.Workplane("XY", origin=(x, y, z)).box(dx,dy,dz,centered=(True,True,False))

def cylinder(d, length, origin, direction):
    return cq.Workplane("XY").newObject([
        cq.Solid.makeCylinder(d / 2, length, cq.Vector(*origin), cq.Vector(*direction))
    ])

def blockout():
    """Reconstructed envelopes and lever locations with rail opening and pivots omitted."""
    base = box(BASE_X,BASE_Y,BASE_T)
    for x in [-1,1]:
        base=base.union(box(YOKE_WALL,2*YOKE_END_R,PIVOT_Z+YOKE_END_R-BASE_T,
                            x=x*(YOKE_INNER_X+YOKE_WALL/2),z=BASE_T))
    ring=box(RING_X,RING_Y,RING_T,z=PIVOT_Z-RING_T/2)
    pointer=box(LINK_WIDTH,LINK_DEPTH,LINK_T,z=PIVOT_Z-LINK_T/2)
    pointer=pointer.union(box(LINK_STEM_X,LINK_STEM_Y,LINK_TOP-PIVOT_Z,z=PIVOT_Z))
    return {"Base/yoke blank":base, "Ring blank":ring, "Pointer blank":pointer}

def make_base():
    base=box(BASE_X,BASE_Y,BASE_T)
    for side in [-1,1]:
        x=side*YOKE_INNER_X
        yoke=box(YOKE_WALL,2*YOKE_END_R,PIVOT_Z-BASE_T,
                 x=x+side*(YOKE_WALL/2),z=BASE_T)
        yoke=yoke.union(cylinder(2*YOKE_END_R,YOKE_WALL,(x,0,PIVOT_Z),(side,0,0)))
        base=base.union(yoke)
    for x,y in itertools.product((-BASE_X_PITCH/2,BASE_X_PITCH/2),(-BASE_Y_PITCH/2,BASE_Y_PITCH/2)):
        base=base.cut(cylinder(BASE_BORE,BASE_T+2,(x,y,-1),(0,0,1)))
    return base.cut(cylinder(PIVOT_BORE,BASE_X+2,(-BASE_X/2-1,0,PIVOT_Z),(1,0,0)))

def make_ring():
    low=PIVOT_Z-RING_T/2
    ring=box(RING_X,RING_Y,RING_T,z=low)
    ring=ring.cut(box(RING_X-2*RING_WALL,RING_Y-2*RING_WALL,RING_T+2,z=low-1))
    ring=ring.cut(cylinder(PIVOT_BORE,RING_X+2,(-RING_X/2-1,0,PIVOT_Z),(1,0,0)))
    ring=ring.cut(cylinder(PIVOT_BORE,RING_Y+2,(0,-RING_Y/2-1,PIVOT_Z),(0,1,0)))
    return ring

def make_link():
    low=PIVOT_Z-LINK_T/2
    blank=box(LINK_WIDTH,LINK_DEPTH,LINK_T,z=low)
    grip_low=LINK_TOP-LINK_GRIP_T
    stem=box(LINK_STEM_X,LINK_STEM_Y,grip_low-PIVOT_Z,z=PIVOT_Z)
    grip=box(LINK_GRIP_X,LINK_GRIP_Y,LINK_GRIP_T,z=grip_low)
    blank=blank.union(stem).union(grip)
    return blank.cut(cylinder(PIVOT_BORE,LINK_DEPTH+2,(0,-LINK_DEPTH/2-1,PIVOT_Z),(0,1,0)))

def pin(entry, outward):
    head=cylinder(HEAD_D,HEAD_T,entry,outward)
    shaft=cylinder(PIN_D,PIN_L,entry,tuple(-v for v in outward))
    return shaft.union(head)

def parts(outer_deg=0.0,inner_deg=0.0):
    ax=(1.0,0.0,PIVOT_Z); ay=(0.0,1.0,PIVOT_Z)
    def tilt_outer(shape):
        return shape.rotate(ORIGIN,ax,outer_deg) if outer_deg else shape
    def tilt_pointer(shape):
        return tilt_outer(shape.rotate(ORIGIN,ay,inner_deg) if inner_deg else shape)
    x=YOKE_INNER_X+YOKE_WALL
    y=RING_Y/2
    return {
       "shoulder-base-yoke":make_base(),
       "shoulder-gimbal-ring":tilt_outer(make_ring()),
       "shoulder-pointer-link":tilt_pointer(make_link()),
       "shoulder-pin-outer-left":pin((-x,0,PIVOT_Z),(-1,0,0)),
       "shoulder-pin-outer-right":pin((x,0,PIVOT_Z),(1,0,0)),
       "shoulder-pin-inner-front":tilt_outer(pin((0,-y,PIVOT_Z),(0,-1,0))),
       "shoulder-pin-inner-rear":tilt_outer(pin((0,y,PIVOT_Z),(0,1,0))),
    }

def verify_stl(path):
    raw=path.read_bytes()
    count,=struct.unpack_from("<I",raw,80)
    assert count and len(raw)==84+50*count, path
    incident=Counter(); orient=Counter()
    for face in struct.iter_unpack("<12fH",raw[84:]):
        a,b,c=[tuple(round(x,5) for x in face[i:i+3]) for i in (3,6,9)]
        assert len({a,b,c})==3 and all(math.isfinite(x) for v in (a,b,c) for x in v),path
        for v,w in ((a,b),(b,c),(c,a)):
            e=tuple(sorted((v,w)))
            incident[e]+=1
            orient[e]+=1 if v<w else -1
    assert set(incident.values())=={2} and not any(orient.values()),path
    return count

def main():
    root=Path(__file__).resolve().parent
    required=parts()
    digital=[]
    for stem,obj in required.items():
        s=obj.val()
        assert len(s.Solids())==1 and s.isValid() and s.Volume()>0,stem
        stp=root/(stem+".step"); stl=root/(stem+".stl")
        cq.exporters.export(s,str(stp))
        cq.exporters.export(s,str(stl),tolerance=.06,angularTolerance=.1)
        imported=cq.importers.importStep(str(stp)).val()
        assert len(imported.Solids())==1 and imported.isValid(),stp
        volume=s.Volume()
        assert math.isclose(imported.Volume(),volume,rel_tol=1e-7),stp
        digital.append(dict(part=stem, step_reimport_valid=True,
                            solid_volume_mm3=round(volume,3), stl_closed_and_oriented=True,
                            stl_triangles=verify_stl(stl)))
    poses=[]
    for outer,inner in itertools.product((-20,0,20),repeat=2):
        posed=required if (outer,inner)==(0,0) else parts(outer,inner)
        maximum=0.0
        for a,b in itertools.combinations(posed.values(),2):
            hit=a.val().intersect(b.val())
            maximum=max(maximum,sum(abs(s.Volume()) for s in hit.Solids()))
        assert maximum < 1e-5, (outer,inner,maximum)
        poses.append(dict(about_base_x_deg=outer,about_local_y_deg=inner,max_overlap_mm3=round(maximum,6)))
    (root/"geometry-checks.json").write_text(json.dumps(dict(parts=digital, static_poses=poses,
       note="Discrete ideal CAD poses only; no continuous sweep or physical testing."),indent=2)+"\n")
    print(f"Verified {len(digital)} exported solids/meshes and {len(poses)} sampled, static assembly poses.")

if __name__=="__main__":
    main()
