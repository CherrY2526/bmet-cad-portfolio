"""Single-axis hip-inspired alignment stand. Bench model; units mm."""

import itertools
import json
import math
import struct
from collections import Counter
from pathlib import Path

import cadquery as cq

BASE_X, BASE_Y, BASE_T = 110., 80., 8.
MOUNT_D, MOUNT_X_PITCH, MOUNT_Y_PITCH = 4.5, 94., 64.
MAST_WIDTH, MAST_Y0, MAST_Y1 = 22., 8., 22.
PIVOT_Z, BORE_D, PIN_D = 96., 6.4, 6.0
R_IN, R_OUT, R_MARK = 52., 70., 63.
FAN_HALF_ANGLE, MARK_DEG = 36., [-30., -15., 0., 15., 30.]
MARK_D, MARK_CENTER_D, MARK_DEPTH = 2.3, 3.4, 1.3
LINK_Y0, LINK_Y1, LINK_TIP_R = -4., 4., 57.
SPACER_OD=12.
PIN_Y0, PIN_Y1, PIN_HEAD_D, PIN_HEAD_T = -4., 16., 11., 3.
PIVOT = (0.,0.,PIVOT_Z)
AXIS = (0.,1.,PIVOT_Z)

def box(dx,dy,dz,x=0,y=0,z=0):
    return cq.Workplane("XY",origin=(x,y,z)).box(dx,dy,dz,centered=(True,True,False))

def cylinder(d,depth,p,v):
    return cq.Workplane("XY").newObject([
        cq.Solid.makeCylinder(d/2,depth,cq.Vector(*p),cq.Vector(*v))])

def point(r,a):
    t=math.radians(a)
    return r*math.sin(t),PIVOT_Z-r*math.cos(t)

def fan():
    outer=[point(R_OUT,a) for a in (-FAN_HALF_ANGLE,0,FAN_HALF_ANGLE)]
    inner=[point(R_IN,a) for a in (-FAN_HALF_ANGLE,0,FAN_HALF_ANGLE)]
    return (cq.Workplane("XZ",origin=(0,MAST_Y1,0))
            .moveTo(*outer[0]).threePointArc(outer[1],outer[2]).lineTo(*inner[2])
            .threePointArc(inner[1],inner[0]).close().extrude(MAST_Y1-MAST_Y0))

def mast():
    t=MAST_Y1-MAST_Y0
    column=box(MAST_WIDTH,t,PIVOT_Z-BASE_T,y=(MAST_Y0+MAST_Y1)/2,z=BASE_T)
    round_top=cylinder(MAST_WIDTH,t,(0,MAST_Y0,PIVOT_Z),(0,1,0))
    return column.union(round_top)

def base_stand():
    result=box(BASE_X,BASE_Y,BASE_T).union(mast()).union(fan())
    for x,y in itertools.product((-MOUNT_X_PITCH/2,MOUNT_X_PITCH/2),(-MOUNT_Y_PITCH/2,MOUNT_Y_PITCH/2)):
        result=result.cut(cylinder(MOUNT_D,BASE_T+2,(x,y,-1),(0,0,1)))
    result=result.cut(cylinder(BORE_D,MAST_Y1-MAST_Y0+2,(0,MAST_Y0-1,PIVOT_Z),(0,1,0)))
    for a in MARK_DEG:
        x,z=point(R_MARK,a)
        result=result.cut(cylinder(MARK_CENTER_D if a==0 else MARK_D,MARK_DEPTH+1,
                                   (x,MAST_Y0-1,z),(0,1,0)))
    return result

def pointer():
    poly=[(-10,PIVOT_Z),(10,PIVOT_Z),(7,PIVOT_Z-38),(6,PIVOT_Z-49),
          (0,PIVOT_Z-LINK_TIP_R),(-6,PIVOT_Z-49),(-7,PIVOT_Z-38)]
    shape=(cq.Workplane("XZ",origin=(0,LINK_Y1,0)).polyline(poly).close().extrude(LINK_Y1-LINK_Y0))
    shape=shape.union(cylinder(20,LINK_Y1-LINK_Y0,(0,LINK_Y0,PIVOT_Z),(0,1,0)))
    return shape.cut(cylinder(BORE_D,LINK_Y1-LINK_Y0+2,(0,LINK_Y0-1,PIVOT_Z),(0,1,0)))

def spacer():
    t=MAST_Y0-LINK_Y1
    return cylinder(SPACER_OD,t,(0,LINK_Y1,PIVOT_Z),(0,1,0)).cut(
           cylinder(BORE_D,t+2,(0,LINK_Y1-1,PIVOT_Z),(0,1,0)))

def pin():
    shaft=cylinder(PIN_D,PIN_Y1-PIN_Y0,(0,PIN_Y0,PIVOT_Z),(0,1,0))
    return shaft.union(cylinder(PIN_HEAD_D,PIN_HEAD_T,(0,PIN_Y0,PIVOT_Z),(0,-1,0)))

def blockout():
    """Reconstructed blanks to explain the initial placement, not a historical sketch."""
    base=box(BASE_X,BASE_Y,BASE_T)
    mast_blank=box(MAST_WIDTH,MAST_Y1-MAST_Y0,PIVOT_Z+MAST_WIDTH/2-BASE_T,
                   y=(MAST_Y0+MAST_Y1)/2,z=BASE_T)
    reference_blank=box(78,MAST_Y1-MAST_Y0,21,y=(MAST_Y0+MAST_Y1)/2,z=PIVOT_Z-R_OUT)
    link_blank=box(18,LINK_Y1-LINK_Y0,LINK_TIP_R+10,y=(LINK_Y0+LINK_Y1)/2,z=PIVOT_Z-LINK_TIP_R)
    return {"Stand envelopes":base.union(mast_blank).union(reference_blank),"Pointer envelope":link_blank}

def parts(angle_deg=0):
    moving=pointer()
    if angle_deg:
        # By convention +a moves the pointer toward model +X in the front view.
        moving=moving.rotate(PIVOT,AXIS,-angle_deg)
    return {"hip-stand":base_stand(),"hip-pointer":moving,"hip-spacer":spacer(),"hip-pivot-pin":pin()}

def mesh_check(path):
    raw=path.read_bytes()
    count,=struct.unpack_from("<I",raw,80)
    assert count and len(raw)==84+count*50,path
    incidence,orient=Counter(),Counter()
    for row in struct.iter_unpack("<12fH",raw[84:]):
        a,b,c=[tuple(round(x,5) for x in row[i:i+3]) for i in (3,6,9)]
        assert len({a,b,c})==3 and all(math.isfinite(x) for v in (a,b,c) for x in v),path
        for v,w in [(a,b),(b,c),(c,a)]:
            e=tuple(sorted((v,w)))
            incidence[e]+=1
            orient[e]+=1 if v<w else -1
    assert set(incidence.values())=={2} and not any(orient.values()),path
    return count

def main():
    out=Path(__file__).resolve().parent
    nominal=parts()
    verification=[]
    for name, model in nominal.items():
        solid=model.val()
        assert len(solid.Solids())==1 and solid.isValid() and solid.Volume()>0,name
        step,stl=out/(name+".step"),out/(name+".stl")
        cq.exporters.export(solid,str(step))
        cq.exporters.export(solid,str(stl),tolerance=.06,angularTolerance=.1)
        imported=cq.importers.importStep(str(step)).val()
        assert imported.isValid() and len(imported.Solids())==1,name
        assert math.isclose(imported.Volume(),solid.Volume(),rel_tol=1e-7),name
        verification.append(dict(part=name, volume_mm3=round(solid.Volume(),3),
            step_reimport_valid=True, stl_closed_and_oriented=True, stl_triangles=mesh_check(stl)))
    marks=[]
    for angle in MARK_DEG:
        tip=cq.Vector(0,0,-LINK_TIP_R)
        v=cq.Vertex.makeVertex(tip.x,0,PIVOT_Z+tip.z).rotate(PIVOT,AXIS,-angle).Center()
        mx,mz=point(R_MARK,angle)
        assert math.isclose(math.hypot(mx-v.x,mz-v.z),R_MARK-LINK_TIP_R,abs_tol=1e-8)
        moving=nominal if angle==0 else parts(angle)
        overlap=max(sum(abs(s.Volume()) for s in a.val().intersect(b.val()).Solids())
                    for a,b in itertools.combinations(moving.values(),2))
        assert overlap<1e-5,(angle,overlap)
        marks.append(dict(mark_deg=angle, max_overlap_mm3=round(overlap,6),
                          tip_to_mark_center_front_view_mm=R_MARK-LINK_TIP_R))
    checks=dict(parts=verification, nominal_mark_poses=marks,
                note="Five discrete unloaded CAD poses; no physical, continuous motion or clinical test.")
    (out/"geometry-checks.json").write_text(json.dumps(checks,indent=2)+"\n")
    print("Verified four solids/meshes and five reference poses.")

if __name__=="__main__":
    main()
