"""V-cradle for positioning a round demonstration tube. Units: millimeters."""
import cadquery as cq

BASE_L, BASE_W, BASE_T = 100, 58, 8
BLOCK_L, BLOCK_W, BLOCK_H = 70, 44, 24
HOLE_D, HOLE_X, HOLE_Y = 4.5, 42, 21
V_HALF_WIDTH, V_FLOOR = 17, 15

def parts():
    base = cq.Workplane("XY").box(BASE_L, BASE_W, BASE_T, centered=(True,True,False))
    support = cq.Workplane("XY", origin=(0,0,BASE_T)).box(BLOCK_L,BLOCK_W,BLOCK_H, centered=(True,True,False))
    top = BASE_T + BLOCK_H
    # Cross section in Y/Z; the cut is swept past both ends of the block.
    cutter = (cq.Workplane("YZ",origin=(-BLOCK_L/2-1,0,0))
              .polyline([(-V_HALF_WIDTH,top),(0,V_FLOOR),(V_HALF_WIDTH,top),
                         (V_HALF_WIDTH,top+2),(-V_HALF_WIDTH,top+2)])
              .close().extrude(BLOCK_L+2))
    drills = (cq.Workplane("XY").workplane(offset=-1)
              .pushPoints([(x,y) for x in [-HOLE_X,HOLE_X] for y in [-HOLE_Y,HOLE_Y]])
              .circle(HOLE_D/2).extrude(BASE_T+2))
    return {"prosthetic-test-cradle":base.union(support).cut(cutter).cut(drills)}
