"""Passive forearm-motion tabletop analogy; no person, force rating, or clinical use.

All dimensions are in mm. X is the shared rotation axis. Exported parts
use their installed positions so they can be overlaid in a STEP viewer.
Run python model.py to regenerate this directory's models and checks.
"""
import json
from pathlib import Path
import math
import struct
from collections import Counter
import cadquery as cq

BASE_X, BASE_Y, BASE_Z = 120.0, 74.0, 8.0
CHEEK_X, CHEEK_WIDTH, CHEEK_TOP = 12.0, 64.0, 57.0
CHEEK_CENTERS = (-36.0, 40.0)
AXIS_Z = 38.0
BORE_D, SHAFT_D, SHAFT_START = 12.6, 12.0, -46.0
DISK_X, DISK_T, DISK_D = 48.0, 6.0, 56.0
KNOB_D, KNOB_LENGTH = 24.0, 10.0
INDEX_R, INDEX_HOLE_D, PIN_D = 22.0, 5.6, 5.0
PIN_START, PIN_HEAD_D, PIN_HEAD_T = 33.0, 10.0, 5.0
INDEX_ANGLES = (0, 90, 180, 270)
MOUNT_D = 4.5
MOUNT_LOCATIONS = [(x, y) for x in (-20.0, 20.0) for y in (-29.0, 29.0)]

def x_cylinder(x, length, diameter, y=0, z=AXIS_Z):
    return cq.Workplane('YZ', origin=(x,y,z)).circle(diameter/2).extrude(length)

def standing_block():
    stand = cq.Workplane('XY').box(BASE_X, BASE_Y, BASE_Z, centered=(True, True, False))
    for x in CHEEK_CENTERS:
        cheek = cq.Workplane('XY',origin=(x,0,BASE_Z-1)).box(
            CHEEK_X,CHEEK_WIDTH,CHEEK_TOP-BASE_Z+1,centered=(True,True,False))
        stand = stand.union(cheek)
    return stand

def blockout():
    """Reconstructed early layout: bosses and envelopes before holes."""
    stand = standing_block()
    rotor = x_cylinder(SHAFT_START,DISK_X-SHAFT_START+1,SHAFT_D)
    rotor = rotor.union(x_cylinder(DISK_X,DISK_T,DISK_D))
    rotor = rotor.union(x_cylinder(DISK_X+DISK_T-1,KNOB_LENGTH+1,KNOB_D))
    return {"indexer-stand":stand,"indexer-rotor":rotor}

def parts():
    blanks = blockout()
    stand = blanks["indexer-stand"].cut(x_cylinder(-BASE_X/2-1,BASE_X+2,BORE_D))
    front_center=CHEEK_CENTERS[1]
    stand = stand.cut(x_cylinder(front_center-CHEEK_X/2-1,CHEEK_X+2,INDEX_HOLE_D,INDEX_R))
    drills = (cq.Workplane('XY',origin=(0,0,-1)).pushPoints(MOUNT_LOCATIONS)
              .circle(MOUNT_D/2).extrude(BASE_Z+2))
    stand=stand.cut(drills)
    rotor = blanks["indexer-rotor"]
    for angle in INDEX_ANGLES:
        y=INDEX_R*math.cos(math.radians(angle))
        z=AXIS_Z+INDEX_R*math.sin(math.radians(angle))
        rotor=rotor.cut(x_cylinder(DISK_X-1,DISK_T+2,INDEX_HOLE_D,y,z))
    pin = x_cylinder(PIN_START,DISK_X+DISK_T-PIN_START+.5,PIN_D,INDEX_R)
    pin = pin.union(x_cylinder(DISK_X+DISK_T,PIN_HEAD_T,PIN_HEAD_D,INDEX_R))
    return {"indexer-stand":stand,"indexer-rotor":rotor,"indexer-pin":pin}

def exploded_parts():
    """Separated layout exposes all three parts for inspection."""
    kit=parts()
    return {"indexer-stand":kit["indexer-stand"],
            "indexer-rotor":kit["indexer-rotor"].translate((21,0,42)),
            "indexer-pin":kit["indexer-pin"].translate((55,0,42))}

def mesh_stats(stl):
    data=stl.read_bytes()
    count=struct.unpack_from("<I",data,80)[0]
    assert len(data)==84+50*count, "Expected a binary STL"
    edges=Counter()
    directions=Counter()
    signed_volume=0.0
    for offset in range(84,len(data),50):
        f=struct.unpack_from("<12fH",data,offset)
        raw=[f[i:i+3] for i in (3,6,9)]
        vertices=[tuple(round(a,5) for a in v) for v in raw]
        assert len(set(vertices))==3
        a,b,c=raw
        signed_volume+=(a[0]*(b[1]*c[2]-b[2]*c[1]) + a[1]*(b[2]*c[0]-b[0]*c[2]) + a[2]*(b[0]*c[1]-b[1]*c[0]))/6
        for a,b in zip(vertices,vertices[1:]+vertices[:1]):
            key=tuple(sorted((a,b)))
            edges[key]+=1
            directions[key]+=1 if a<b else -1
    assert set(edges.values())=={2} and set(directions.values())=={0}
    assert signed_volume>0
    return count,signed_volume

def export_all():
    folder=Path(__file__).resolve().parent
    kit=parts()
    checks={"units":"mm","note":"Digital CAD checks only; no fabrication, fit trial, load test or clinical validation.","parts":{}}
    for name, part in kit.items():
        solid=part.val()
        assert len(part.solids().vals())==1 and solid.isValid()
        step=folder/(name+".step")
        stl=folder/(name+".stl")
        cq.exporters.export(part,str(step))
        cq.exporters.export(part,str(stl),tolerance=.05,angularTolerance=.13)
        restored=cq.importers.importStep(str(step))
        assert len(restored.solids().vals())==1 and restored.val().isValid()
        triangles, mvol=mesh_stats(stl)
        assert abs(mvol-solid.Volume())/solid.Volume()<.025
        b=solid.BoundingBox()
        checks["parts"][name]={"STEP_valid_solids":1,"STL_watertight":True,"STL_triangles":triangles,
           "nominal_xyz":[round(b.xlen,3),round(b.ylen,3),round(b.zlen,3)],
           "volume_mm3":round(solid.Volume(),3)}
    a,b,c=(x.val() for x in kit.values())
    for l,r in ((a,b),(a,c),(b,c)):
        assert l.intersect(r).Volume()<1e-5
    free_check=[]
    for angle in range(0,360,15):
        moved=b.rotate((0,0,AXIS_Z),(1,0,AXIS_Z),angle)
        assert moved.intersect(a).Volume()<1e-5,angle
        free_check.append(angle)
        if angle in INDEX_ANGLES:
            assert moved.intersect(c).Volume()<1e-5,angle
    assert b.rotate((0,0,AXIS_Z),(1,0,AXIS_Z),45).intersect(c).Volume()>1
    checks.update({"assembly_interference_mm3":0,
       "pin_removed_no_stand_interference_at_sample_angles_degrees":free_check,
       "pin_inserted_no_interference_at_index_angles_degrees":list(INDEX_ANGLES),
       "nominal_shaft_diametral_clearance_mm":round(BORE_D-SHAFT_D,3),
       "nominal_pin_diametral_clearance_mm":round(INDEX_HOLE_D-PIN_D,3),
       "nominal_stand_to_disk_axial_gap_mm":DISK_X-(CHEEK_CENTERS[1]+CHEEK_X/2)})
    (folder/"geometry-checks.json").write_text(json.dumps(checks,indent=2)+"\n")

if __name__=="__main__":
    export_all()
