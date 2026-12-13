"""Illustrative fixed-end bracket for a bar load-cell demo. Units: mm."""
import cadquery as cq

BASE_L, BASE_W, BASE_T = 92, 40, 5
PAD_L, PAD_W, PAD_H, PAD_X = 30, 26, 12, -27
SENSOR_PITCH, SENSOR_HOLE = 15, 4.3
BASE_HOLE = 4.5

def parts():
    base = cq.Workplane("XY").box(BASE_L,BASE_W,BASE_T,centered=(True,True,False))
    pad = (cq.Workplane("XY",origin=(PAD_X,0,BASE_T))
           .box(PAD_L,PAD_W,PAD_H,centered=(True,True,False)))
    base_drills = (cq.Workplane("XY",origin=(0,0,-1))
                   .pushPoints([(x,y) for x in [-39,39] for y in [-16,16]])
                   .circle(BASE_HOLE/2).extrude(BASE_T+2))
    pad_drills = (cq.Workplane("XY",origin=(0,0,-1))
                  .pushPoints([(PAD_X-SENSOR_PITCH/2,0),(PAD_X+SENSOR_PITCH/2,0)])
                  .circle(SENSOR_HOLE/2).extrude(BASE_T+PAD_H+2))
    return {"load-cell-mount":base.union(pad).cut(base_drills).cut(pad_drills)}
