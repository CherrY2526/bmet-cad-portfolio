"""Open-channel cable organizer for a nonclinical workbench. Units: mm."""
import cadquery as cq

LENGTH, WIDTH, HEIGHT = 84, 28, 14
CHANNELS = [(-24,4), (0,6), (24,8)]  # (center x, diameter)
HOLE_D, HOLE_X = 4.5, 36
LEAD_IN_DEPTH, LEAD_IN_RELIEF = 1.25, 0.75

def parts():
    body = cq.Workplane("XY").box(LENGTH,WIDTH,HEIGHT,centered=(True,True,False))
    for x,d in CHANNELS:
        cutter = cq.Solid.makeCylinder(d/2,WIDTH+2,cq.Vector(x,-WIDTH/2-1,HEIGHT),cq.Vector(0,1,0))
        body = body.cut(cutter)
        for sign in (-1,1):
            end = cq.Vector(x,sign*WIDTH/2,HEIGHT)
            taper = cq.Solid.makeCone(d/2+LEAD_IN_RELIEF,d/2,LEAD_IN_DEPTH,
                                     end,cq.Vector(0,-sign,0))
            body = body.cut(taper)
    drills = (cq.Workplane("XY",origin=(0,0,-1)).pushPoints([(-HOLE_X,0),(HOLE_X,0)])
              .circle(HOLE_D/2).extrude(HEIGHT+2))
    return {"bench-cable-comb":body.cut(drills)}
