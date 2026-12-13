"""Tabletop ankle-pitch fixture for a flat, unloaded dummy sample only.

The base and wedges export in a seated coordinate system; the dummy sample
exports tilted for the +10 deg reference assembly. All dimensions are in mm.
Run 'python model.py' with CadQuery 2.7 to rebuild exports and digital checks.
"""
from pathlib import Path
from collections import Counter
import json
import math
import struct
import cadquery as cq

BASE_L, BASE_W, BASE_H = 144.0, 84.0, 8.0
POCKET_L, POCKET_W, POCKET_D = 124.6, 64.6, 2.0
INSERT_L, INSERT_W, HEEL_H = 124.0, 64.0, 7.0
DUMMY_L, DUMMY_W, DUMMY_THICK = 100.0, 50.0, 5.0
DUMMY_CORNER_R, NOTCH_R = 3.0, 6.0
ANGLES = (0, 5, 10)
DISPLAY_ANGLE = 10
SEAT_Z = BASE_H-POCKET_D

def base_blank():
    return cq.Workplane("XY").box(BASE_L,BASE_W,BASE_H,centered=(True,True,False))

def base():
    recess = cq.Workplane("XY",origin=(0,0,SEAT_Z)).box(
        POCKET_L,POCKET_W,POCKET_D+1,centered=(True,True,False))
    notches = (cq.Workplane("XY",origin=(0,0,SEAT_Z))
               .pushPoints([(0,-POCKET_W/2),(0,POCKET_W/2)])
               .circle(NOTCH_R).extrude(POCKET_D+1))
    return base_blank().cut(recess).cut(notches)

def wedge(angle):
    half=INSERT_L/2
    rise=INSERT_L*math.tan(math.radians(angle))
    # The XZ plane extrudes toward -Y; start at +W/2 for symmetric width.
    return (cq.Workplane("XZ",origin=(0,INSERT_W/2,SEAT_Z))
            .polyline([(-half,0),(half,0),(half,HEEL_H+rise),(-half,HEEL_H)])
            .close().extrude(INSERT_W))

def sample(angle):
    z=SEAT_Z+HEEL_H+(INSERT_L/2)*math.tan(math.radians(angle))
    return (cq.Workplane("XY").box(DUMMY_L,DUMMY_W,DUMMY_THICK,
            centered=(True,True,False)).edges("|Z").fillet(DUMMY_CORNER_R)
            .rotate((0,0,0),(0,1,0),-angle).translate((0,0,z)))

def parts():
    return {"locator-base":base(),f"wedge-{DISPLAY_ANGLE:02d}deg":wedge(DISPLAY_ANGLE),
            "dummy-plate":sample(DISPLAY_ANGLE)}

def blockout():
    # Early envelopes use the same notional dimensions but no locating cuts
    # or slope. Offset upward to show the geometry as a stack, not a collision.
    return {"locator-base":base_blank(),"insert-blank":wedge(0).translate((0,0,POCKET_D)),
            "dummy-plate":sample(0).translate((0,0,POCKET_D))}

def exploded_parts():
    kit=parts()
    return {"locator-base":kit["locator-base"],
            f"wedge-{DISPLAY_ANGLE:02d}deg":kit[f"wedge-{DISPLAY_ANGLE:02d}deg"].translate((0,0,16)),
            "dummy-plate":kit["dummy-plate"].translate((0,0,34))}

def binary_stl_info(path):
    data=path.read_bytes()
    count=struct.unpack_from("<I",data,80)[0]
    assert len(data)==84+50*count
    degree=Counter()
    orientation=Counter()
    volume=0.0
    for off in range(84,len(data),50):
        fields=struct.unpack_from("<12fH",data,off)
        raw=[fields[i:i+3] for i in (3,6,9)]
        p=[tuple(round(x,5) for x in n) for n in raw]
        assert len(set(p))==3
        a,b,c=raw
        volume+=(a[0]*(b[1]*c[2]-b[2]*c[1])+a[1]*(b[2]*c[0]-b[0]*c[2])+a[2]*(b[0]*c[1]-b[1]*c[0]))/6
        for i,j in zip(p,p[1:]+p[:1]):
            key=tuple(sorted((i,j)))
            degree[key]+=1
            orientation[key]+=1 if i<j else -1
    assert set(degree.values())=={2} and set(orientation.values())=={0} and volume>0
    return count,volume

def export_all():
    folder=Path(__file__).resolve().parent
    kit=parts()
    kit.update({f"wedge-{a:02d}deg":wedge(a) for a in ANGLES if a!=DISPLAY_ANGLE})
    checks={"units":"mm","note":"Digital CAD only; no fabricated parts, load tests, or clinical evaluation.","parts":{}}
    for name,part in kit.items():
        solid=part.val()
        assert len(part.solids().vals())==1 and solid.isValid()
        step=folder/(name+".step"); stl=folder/(name+".stl")
        cq.exporters.export(part,str(step))
        imported=cq.importers.importStep(str(step))
        assert len(imported.solids().vals())==1 and imported.val().isValid()
        cq.exporters.export(part,str(stl),tolerance=.04,angularTolerance=.12)
        tris,vol=binary_stl_info(stl)
        assert abs(vol-solid.Volume())/solid.Volume()<.005
        checks["parts"][name]={"STEP_valid_solids":1,"STL_watertight":True,"STL_triangles":tris}
    checks["per_angle"]={}
    b=base().val()
    for angle in ANGLES:
        w,d=wedge(angle).val(),sample(angle).val()
        znormal=lambda face: face.normalAt().z
        upper=next(f for f in w.Faces() if znormal(f)>.9)
        lower=next(f for f in d.Faces() if znormal(f)<-.9)
        n=upper.normalAt()
        pitch=math.degrees(math.atan2(-n.x,n.z))
        assert abs(pitch-angle)<1e-8
        assert abs(upper.normalAt().dot(lower.normalAt())+1)<1e-8
        assert abs((lower.Center()-upper.Center()).dot(n))<1e-8
        support=upper.intersect(lower).Area()
        assert abs(support-lower.Area())<1e-5, (angle,support,lower.Area())
        assert b.distance(w)<1e-8 and w.distance(d)<1e-8
        assert all(x.intersect(y).Volume()<1e-6 for x,y in ((b,w),(w,d),(b,d)))
        checks["per_angle"][str(angle)]={"measured_plane_angle_deg":round(pitch,8),
             "dummy_base_face_contact_area_mm2":round(support,4),"zero_solid_overlap":True,
             "insert_seat_contact":True}
    (folder/"geometry-checks.json").write_text(json.dumps(checks,indent=2)+"\n")

if __name__=="__main__":
    export_all()
