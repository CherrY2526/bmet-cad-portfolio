"""Two-part screw-lid enclosure for low-voltage bench electronics. Units: mm."""
import cadquery as cq

LENGTH, WIDTH, HEIGHT = 84, 56, 24
WALL, FLOOR, LID_T = 3, 3, 3
POST_R, PILOT_D, LID_HOLE = 4, 2.6, 3.4
PORT_W, PORT_H, PORT_Z, PORT_R = 12, 8, 10, 1.5
POSTS = [(x,y) for x in [-36,36] for y in [-22,22]]

def box(l,w,h,z=0,x=0,y=0):
    return cq.Workplane("XY",origin=(x,y,z)).box(l,w,h,centered=(True,True,False))

def parts():
    body = box(LENGTH,WIDTH,HEIGHT).cut(box(LENGTH-2*WALL,WIDTH-2*WALL,HEIGHT,FLOOR))
    pillars = (cq.Workplane("XY",origin=(0,0,FLOOR)).pushPoints(POSTS)
               .circle(POST_R).extrude(HEIGHT-FLOOR))
    pilots = (cq.Workplane("XY",origin=(0,0,FLOOR)).pushPoints(POSTS)
              .circle(PILOT_D/2).extrude(HEIGHT-FLOOR+1))
    port = (box(WALL+2,PORT_W,PORT_H,PORT_Z-PORT_H/2,x=LENGTH/2-WALL/2)
            .edges('|X').fillet(PORT_R))
    body = body.union(pillars).cut(pilots).cut(port)
    lid_drills = (cq.Workplane("XY",origin=(0,0,-1)).pushPoints(POSTS)
                  .circle(LID_HOLE/2).extrude(LID_T+2))
    lid = box(LENGTH,WIDTH,LID_T).cut(lid_drills)
    return {"sensor-enclosure-body":body, "sensor-enclosure-lid":lid}
