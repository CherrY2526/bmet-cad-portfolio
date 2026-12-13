"""Elbow flexion stop concept; millimeters, angles in degrees.

This hand-driven tabletop model represents a simplified single axis. It is
not a patient aid, brace, or validated range-of-motion device.
"""
from pathlib import Path
from math import cos, sin, radians
import json
from collections import Counter
from struct import unpack_from
import cadquery as cq

FIXED_R, FIXED_T, FIXED_REACH, FIXED_HANDLE_W = 26.5, 8.0, 57.0, 20.0
MOVING_R, MOVING_T, MOVING_REACH, MOVING_HANDLE_W = 12.0, 7.0, 66.0, 16.0
LAYER_GAP = 1.0
BORE_D, SHAFT_D, HEAD_D, HEAD_T = 8.0, 7.6, 13.0, 3.0
TRACK_R, TRACK_W, STOP_D = 20.0, 5.6, 5.0
START_DEG, END_DEG, DISPLAY_DEG = 0.0, 120.0, 50.0
PEG_LOW_Z = 4.0
ARM_BOTTOM = FIXED_T+LAYER_GAP

def cylinder(x,y,z,r,h):
    return cq.Workplane("XY",origin=(x,y,z)).circle(r).extrude(h)

def blank(radius, reach, width, z, thickness, direction):
    # Handle reaches the model envelope at its rounded outer tip.
    center=direction*(reach-width/2)
    web=cq.Workplane("XY",origin=(center/2,0,z)).box(
        abs(center),width,thickness,centered=(True,True,False))
    return cylinder(0,0,z,radius,thickness).union(web).union(
        cylinder(center,0,z,width/2,thickness))

def polar(r, angle):
    a=radians(angle)
    return r*cos(a),r*sin(a)

def track_cut():
    outer,inner=TRACK_R+TRACK_W/2,TRACK_R-TRACK_W/2
    mid=(START_DEG+END_DEG)/2
    sector=(cq.Workplane("XY",origin=(0,0,-1))
            .moveTo(*polar(outer,START_DEG))
            .threePointArc(polar(outer,mid),polar(outer,END_DEG))
            .lineTo(*polar(inner,END_DEG))
            .threePointArc(polar(inner,mid),polar(inner,START_DEG))
            .close().extrude(FIXED_T+2))
    for a in (START_DEG,END_DEG):
        sector=sector.union(cylinder(*polar(TRACK_R,a),-1,TRACK_W/2,FIXED_T+2))
    return sector

def parts(angle=DISPLAY_DEG):
    fixed=blank(FIXED_R,FIXED_REACH,FIXED_HANDLE_W,0,FIXED_T,-1)
    fixed=fixed.cut(track_cut()).cut(cylinder(0,0,-1,BORE_D/2,FIXED_T+2))
    moving=blank(MOVING_R,MOVING_REACH,MOVING_HANDLE_W,ARM_BOTTOM,MOVING_T,1)
    moving=moving.union(cylinder(TRACK_R,0,PEG_LOW_Z,STOP_D/2,ARM_BOTTOM-PEG_LOW_Z+0.5))
    moving=moving.cut(cylinder(0,0,ARM_BOTTOM-1,BORE_D/2,MOVING_T+2))
    moving=moving.rotate((0,0,0),(0,0,1),angle)
    shaft_len=ARM_BOTTOM+MOVING_T
    pin=cylinder(0,0,0,SHAFT_D/2,shaft_len+0.1)
    pin=pin.union(cylinder(0,0,shaft_len,HEAD_D/2,HEAD_T))
    return {"fixed-track-link":fixed,"moving-stop-link":moving,"pivot-pin":pin}

def early():
    return [blank(FIXED_R,FIXED_REACH,FIXED_HANDLE_W,0,FIXED_T,-1),
        blank(MOVING_R,MOVING_REACH,MOVING_HANDLE_W,ARM_BOTTOM,MOVING_T,1)
             .rotate((0,0,0),(0,0,1),DISPLAY_DEG)]

def validations():
    clearance={}
    for angle in [-3,0,30,50,60,90,120,123]:
        q=parts(angle)
        f=q["fixed-track-link"]; m=q["moving-stop-link"]
        inter=f.intersect(m).val().Volume()
        clearance[str(angle)]=round(inter,7)
        if 0<=angle<=120:
            assert inter<1e-6,(angle,inter)
        else:
            assert inter>1,(angle,inter)
    p=parts()
    for q in p.values():
        assert len(q.solids().vals())==1 and q.val().isValid()
    for a,b in (("fixed-track-link","pivot-pin"),("moving-stop-link","pivot-pin")):
        assert p[a].intersect(p[b]).val().Volume()<1e-6
    return clearance

def validate_mesh(path):
    # CadQuery writes binary STL. Each directed triangle edge must occur
    # exactly once and have a matching reverse edge after vertex welding.
    data=path.read_bytes()
    count=unpack_from("<I",data,80)[0]
    assert count>0 and len(data)==84+50*count
    edges=Counter()
    for i in range(count):
        values=unpack_from("<9f",data,84+50*i+12)
        vertices=[tuple(round(v,5) for v in values[j:j+3]) for j in (0,3,6)]
        assert len(set(vertices))==3
        edges.update((vertices[j],vertices[(j+1)%3]) for j in range(3))
    assert all(n==1 and edges[b,a]==1 for (a,b),n in edges.items())
    return count

def export(folder=None):
    folder=Path(folder or Path(__file__).parent)
    clearances=validations()
    verified={}
    for name, shape in parts().items():
        step=folder/(name+".step")
        cq.exporters.export(shape,str(step))
        stl=folder/(name+".stl")
        cq.exporters.export(shape,str(stl),tolerance=.07,angularTolerance=.12)
        imported=cq.importers.importStep(str(step))
        assert len(imported.solids().vals())==1 and imported.val().isValid()
        assert abs(imported.val().Volume()-shape.val().Volume())<.03
        verified[name]={"step_reimport":"one valid solid","volume_mm3":round(shape.val().Volume(),3),
                        "stl_closed_consistent_triangle_count":validate_mesh(stl)}
    (folder/"geometry-checks.json").write_text(json.dumps({
        "parts":verified,
        "nominal_pose_checks_fixed_vs_moving_intersection_mm3":clearances,
        "scope":"Nominal geometry at discrete poses only. No fabrication, FEA, clinical or physical testing."},indent=2)+"\n")

if __name__=="__main__":
    export()
