"""Passive four-bar tracking model with a visible tracing point. mm and degrees."""
from pathlib import Path
from math import sqrt, hypot, cos, sin, radians
import cadquery as cq
import json
from collections import Counter
from struct import unpack_from

BASE_PITCH, IN_LINK, OUT_LINK, TOP_LINK = 55., 30., 36., 45.
BASE_W, BASE_T = 28., 6.
LINK_W, LINK_T, GAP = 14., 5., 1.
BORE, PIN, HEAD, HEAD_T = 6., 5.6, 10., 2.5
TRACE_OFFSET, TRACE_D, TRACE_PAD_R = 13., 3., 4.75
DISPLAY_DEG = 63.
A, D = (0.,0.), (BASE_PITCH,0.)
LINK_BOTTOM = BASE_T+GAP
TOP_BOTTOM = LINK_BOTTOM+LINK_T+GAP
A_HEAD = LINK_BOTTOM+LINK_T
B_HEAD = TOP_BOTTOM+LINK_T

def point_on_circle(origin, r, theta):
    return origin[0]+r*cos(radians(theta)), origin[1]+r*sin(radians(theta))

def pose(angle=DISPLAY_DEG):
    b=point_on_circle(A, IN_LINK, angle)
    # Find the positive-sided intersection of circles about B and D.
    dx,dy=D[0]-b[0],D[1]-b[1]
    distance=hypot(dx,dy)
    if not abs(TOP_LINK-OUT_LINK)<distance<TOP_LINK+OUT_LINK:
        raise ValueError("No two distinct four-bar solutions at this angle")
    u,v=dx/distance,dy/distance
    along=(TOP_LINK**2-OUT_LINK**2+distance**2)/(2*distance)
    perp=sqrt(TOP_LINK**2-along**2)
    c=(b[0]+along*u-perp*v,b[1]+along*v+perp*u)
    trace=((b[0]+c[0])/2-(c[1]-b[1])/TOP_LINK*TRACE_OFFSET,
           (b[1]+c[1])/2+(c[0]-b[0])/TOP_LINK*TRACE_OFFSET)
    return b,c,trace

def cylinder(point,z,r,h):
    return cq.Workplane("XY",origin=(*point,z)).circle(r).extrude(h)

def link(p,q,z,width,t):
    dx,dy=q[0]-p[0],q[1]-p[1]
    length=hypot(dx,dy)
    nx,ny=-dy/length*width/2,dx/length*width/2
    points=[(p[0]+nx,p[1]+ny),(q[0]+nx,q[1]+ny),(q[0]-nx,q[1]-ny),(p[0]-nx,p[1]-ny)]
    bridge=cq.Workplane("XY",origin=(0,0,z)).polyline(points).close().extrude(t)
    return bridge.union(cylinder(p,z,width/2,t)).union(cylinder(q,z,width/2,t))

def pivots(shape,points,z,t):
    for p in points:
        shape=shape.cut(cylinder(p,z-1,BORE/2,t+2))
    return shape

def pin(p,z,head_z):
    return cylinder(p,z,PIN/2,head_z-z+.1).union(cylinder(p,head_z,HEAD/2,HEAD_T))

def early(angle=DISPLAY_DEG):
    b,c,_=pose(angle)
    return [link(A,D,0,BASE_W,BASE_T),link(A,b,LINK_BOTTOM,LINK_W,LINK_T),
        link(D,c,LINK_BOTTOM,LINK_W,LINK_T),link(b,c,TOP_BOTTOM,LINK_W,LINK_T)]

def parts(angle=DISPLAY_DEG):
    b,c,trace=pose(angle)
    base,input_link,output_link,coupler=early(angle)
    # Add an integral witness eye at the off-axis point.
    wing=cq.Workplane("XY",origin=(0,0,TOP_BOTTOM)).polyline([b,c,trace]).close().extrude(LINK_T)
    coupler=coupler.union(wing).union(cylinder(trace,TOP_BOTTOM,TRACE_PAD_R,LINK_T))
    coupler=coupler.cut(cylinder(trace,TOP_BOTTOM-1,TRACE_D/2,LINK_T+2))
    return {
        "pivot-base":pivots(base,[A,D],0,BASE_T),
        "input-link":pivots(input_link,[A,b],LINK_BOTTOM,LINK_T),
        "output-link":pivots(output_link,[D,c],LINK_BOTTOM,LINK_T),
        "trace-coupler":pivots(coupler,[b,c],TOP_BOTTOM,LINK_T),
        "base-pin-a":pin(A,0,A_HEAD),
        "base-pin-d":pin(D,0,A_HEAD),
        "upper-pin-b":pin(b,LINK_BOTTOM,B_HEAD),
        "upper-pin-c":pin(c,LINK_BOTTOM,B_HEAD),
    }

def validate_mesh(path):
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
    clearance={}
    track={}
    for theta in (35,45,55,63,75,85,95,105):
        b,c,t=pose(theta)
        assert abs(hypot(*b)-IN_LINK)<1e-8
        assert abs(hypot(c[0]-D[0],c[1]-D[1])-OUT_LINK)<1e-8
        assert abs(hypot(c[0]-b[0],c[1]-b[1])-TOP_LINK)<1e-8
        p=parts(theta)
        shapes=[x.val() for x in p.values()]
        # Independent pairwise nominal volume checks (touching surfaces are OK).
        overlaps=[x.intersect(y).Volume() for i,x in enumerate(shapes) for y in shapes[i+1:]]
        assert max(overlaps)<1e-6,(theta,max(overlaps))
        clearance[str(theta)]=round(max(overlaps),7)
        track[str(theta)]={"x_mm":round(t[0],3),"y_mm":round(t[1],3),
                          "radius_from_A_mm":round(hypot(*t),3)}
    verified={}
    for name,shape in parts().items():
        assert len(shape.solids().vals())==1 and shape.val().isValid()
        step=folder/(name+".step");stl=folder/(name+".stl")
        cq.exporters.export(shape,str(step))
        cq.exporters.export(shape,str(stl),tolerance=.07,angularTolerance=.12)
        imported=cq.importers.importStep(str(step))
        assert len(imported.solids().vals())==1 and imported.val().isValid()
        assert abs(imported.val().Volume()-shape.val().Volume())<.03
        verified[name]={"step_reimport":"one valid solid","volume_mm3":round(shape.val().Volume(),3),
                        "stl_closed_consistent_triangle_count":validate_mesh(stl)}
    (folder/"geometry-checks.json").write_text(json.dumps({
        "parts":verified,"max_pairwise_nominal_intersection_mm3":clearance,
        "trace_witness_from_A":track,
        "scope":"Nominal posed checks only; no continuous sweep, load, anatomical validation, or physical testing."},indent=2)+"\n")

if __name__=="__main__":
    export()
