"""Bench-only geometry comparison: R75 rocker and flat control, in mm."""
from collections import Counter
from math import isclose, radians, sqrt
from pathlib import Path
import json
import struct
import cadquery as cq

TRACK_L, TRACK_W, TRACK_T = 140., 86., 5.
L, W, H, R = 80., 26., 18., 75.
CURVED_Y, FLAT_Y = -22., 22.
MARK_X = (-40., -20., 0., 20., 40.)
POSES = (-15, -10, 0, 10, 15)

def rect(l,w,h,z=0,x=0,y=0):
    return cq.Workplane("XY", origin=(x,y,z)).box(l,w,h,centered=(True,True,False))

def track(blank=False):
    part = rect(TRACK_L,TRACK_W,TRACK_T).edges("|Z").fillet(3.)
    if not blank:
        groove = .7
        for x in MARK_X:
            part = part.cut(rect(1.4 if x==0 else 1.0,10 if x==0 else 7,groove+.1,TRACK_T-groove,x))
    return part

def flat():
    return rect(L,W,H,TRACK_T,y=FLAT_Y)

def rocker(blank=False):
    block = rect(L,W,H,TRACK_T,y=CURVED_Y)
    if blank:
        return block
    # The cylindrical axis is parallel to Y. The board contacts its lowest point.
    disk = cq.Solid.makeCylinder(R, W+2, cq.Vector(0,CURVED_Y-W/2-1,TRACK_T+R),cq.Vector(0,1,0))
    return block.intersect(disk)

def parts():
    return {"rocker-test-track":track(),"r75-curved-rocker":rocker(),"flat-control-block":flat()}

def blockout_parts():
    return {"track blank":track(blank=True),"rocker blank":rocker(blank=True),"flat blank":flat()}

def solid(s):
    assert s.isValid() and len(s.Solids())==1 and s.Volume()>0
    return s.Volume()

def mesh(path, vol):
    raw=path.read_bytes()
    n,=struct.unpack_from("<I",raw,80)
    assert n and len(raw)==84+50*n
    edges,wind=Counter(),Counter()
    total=0.
    for row in struct.iter_unpack("<12fH",raw[84:]):
        a,b,c=[tuple(round(v,5) for v in row[i:i+3]) for i in (3,6,9)]
        assert len({a,b,c})==3
        for u,v in ((a,b),(b,c),(c,a)):
            e=tuple(sorted((u,v)));edges[e]+=1;wind[e]+=1 if u<v else -1
        total+=(a[0]*(b[1]*c[2]-b[2]*c[1])+a[1]*(b[2]*c[0]-b[0]*c[2])+a[2]*(b[0]*c[1]-b[1]*c[0]))/6
    assert set(edges.values())=={2} and not any(wind.values()) and total>0 and isclose(total,vol,rel_tol=.005)
    return n

def overlap(a,b):
    return sum(s.Volume() for s in a.intersect(b).Solids())

def main():
    folder=Path(__file__).resolve().parent
    data=parts()
    bed,curve,control=(data[k].val() for k in ("rocker-test-track","r75-curved-rocker","flat-control-block"))
    rows=[]
    for stem,p in data.items():
        s=p.val();vol=solid(s);bb=s.BoundingBox()
        step,stl=(folder/f"{stem}.{extension}" for extension in ("step","stl"))
        cq.exporters.export(s,str(step));cq.exporters.export(s,str(stl),tolerance=.06,angularTolerance=.1)
        assert isclose(vol,solid(cq.importers.importStep(str(step)).val()),rel_tol=1e-7)
        rows.append(dict(part=stem,envelope_mm=[round(v,3) for v in (bb.xlen,bb.ylen,bb.zlen)],
                         solid_volume_mm3=round(vol,3),stl_triangles=mesh(stl,vol),
                         step_reimport_valid=True,stl_closed_and_oriented=True))
    assert max(overlap(curve,control),overlap(curve,bed),overlap(control,bed)) < 1e-6
    sag=R-sqrt(R**2-(L/2)**2)
    assert abs(sag-11.5571123)<.005
    pivot=(0,CURVED_Y,TRACK_T+R)
    poses=[]
    for a in POSES:
        shift=R*radians(a)
        p=curve.rotate(pivot,(0,CURVED_Y+1,TRACK_T+R),a).translate((shift,0,0))
        bb=p.BoundingBox()
        assert abs(bb.zmin-TRACK_T)<.0001 and -TRACK_L/2<bb.xmin<bb.xmax<TRACK_L/2
        v=overlap(p,bed)
        assert v < 1e-6
        poses.append(dict(tilt_deg=a,nominal_rolling_shift_mm=round(shift,3),track_penetration_mm3=round(v,9)))
    (folder/'geometry-checks.json').write_text(json.dumps(
      {"parts":rows,"sagitta_mm":round(sag,3),"pose_checks":poses,
       "scope":"Ideal CAD geometry only; not a friction, force, wear, or gait test."},indent=2)+"\n")
if __name__ == "__main__":
    main()
