"""Three-radius guide for comparing bends in scrap tubing. Units: mm."""
import cadquery as cq

LENGTH, WIDTH, BASE_T, POST_H = 162, 76, 5, 10
POSTS = [(-58,-4,12),(-13,-4,18),(48,-4,24)]  # (x, y, outside radius)
MOUNT_X, MOUNT_Y, MOUNT_D = 74, 31, 4.5

def parts():
    base = cq.Workplane("XY").box(LENGTH,WIDTH,BASE_T,centered=(True,True,False))
    # Trim each circular guide to a semicircle with a common open edge.
    cutoff = (cq.Workplane("XY",origin=(0,-4,BASE_T))
              .box(LENGTH,WIDTH,POST_H,centered=(True,False,False)))
    for x,y,radius in POSTS:
        post = cq.Workplane("XY",origin=(x,y,BASE_T)).circle(radius).extrude(POST_H)
        base = base.union(post.intersect(cutoff))
    holes = (cq.Workplane("XY",origin=(0,0,-1))
             .pushPoints([(x,y) for x in [-MOUNT_X,MOUNT_X] for y in [-MOUNT_Y,MOUNT_Y]])
             .circle(MOUNT_D/2).extrude(BASE_T+2))
    return {"tubing-bend-jig":base.cut(holes)}
