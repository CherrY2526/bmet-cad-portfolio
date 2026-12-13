"""Pylon offset measurement jig: an unloaded bench comparison aid only.
Units mm; exported at cursor X=0. Open rail permits manual lift-off.
"""
from pathlib import Path
import cadquery as cq

BASE_X = 120.0
BASE_Y = 58.0
BASE_T = 6.0
CORNER_R = 2.0
RAIL_X = 100.0
RAIL_W = 10.0
RAIL_H = 5.0
RAIL_Y = -7.0
CURSOR_X = 18.0
CURSOR_Y = 18.0
CURSOR_H = 9.0
BOTTOM_GAP = 0.0
CHANNEL_W = 10.6
CHANNEL_H = 5.5
TICK_X = tuple(range(-40, 41, 10))
TICK_DEPTH = 0.6
MOUNT_D = 4.5
MOUNT_X = 53.0
MOUNT_Y = 19.0
READOUT_TIP_Y = 11.2
SIGHT_TIP_Y = -33.0
POINTER_T = 3.5

def block(x, y, z, x0=0.0, y0=0.0, z0=0.0):
    return cq.Workplane("XY").box(x, y, z, centered=(True, True, False)).translate((x0,y0,z0))

def base(blank=False):
    p = block(BASE_X, BASE_Y, BASE_T)
    rail = block(RAIL_X, RAIL_W, RAIL_H, y0=RAIL_Y, z0=BASE_T)
    if blank:
        return p.union(rail)
    p = p.edges("|Z").fillet(CORNER_R).union(rail)
    for x in (-MOUNT_X, MOUNT_X):
        p = p.cut(cq.Workplane("XY").center(x,MOUNT_Y).circle(MOUNT_D/2).extrude(BASE_T))
    for x in TICK_X:
        length = 10.0 if x==0 else (7.4 if x%20==0 else 5.0)
        width = 1.3 if x==0 else 1.0
        p = p.cut(block(width,length,TICK_DEPTH,x,12.1+length/2,BASE_T-TICK_DEPTH))
    # End and center datum labels are tool-independent line-segment recesses.
    # Write -40 / 0 / +40 upright from the pointer side.
    digit_4 = [(0,1,2.4,1), (0,1,0,4.2), (2.4,0,2.4,4.2)]
    digit_0 = [(0,0,2.4,0), (0,0,0,4.2), (0,4.2,2.4,4.2), (2.4,0,2.4,4.2)]
    minus = [(0,2.1,2.4,2.1)]
    plus = minus + [(1.2,0.9,1.2,3.3)]
    # All strokes are axial so CAD remains font-independent.
    for x, glyphs, y in [(-40,(minus,digit_4,digit_0),20.8),
                         (0,(digit_0,),23.0),
                         (40,(plus,digit_4,digit_0),20.8)]:
        start=x-(3.4*(len(glyphs)-1)+2.4)/2
        for i, glyph in enumerate(glyphs):
            dx=start+3.4*i
            for x1,y1,x2,y2 in glyph:
                stroke=0.66
                mark=block(abs(x2-x1)+stroke,abs(y2-y1)+stroke,TICK_DEPTH,dx+(x1+x2)/2,y+(y1+y2)/2,BASE_T-TICK_DEPTH)
                p=p.cut(mark)
    return p

def cursor(blank=False):
    z = BASE_T + BOTTOM_GAP
    p = block(CURSOR_X,CURSOR_Y,CURSOR_H,y0=RAIL_Y,z0=z)
    if blank:
        return p
    channel = block(CURSOR_X+2, CHANNEL_W, CHANNEL_H, y0=RAIL_Y, z0=z)
    p = p.cut(channel)
    root_pos = RAIL_Y+CURSOR_Y/2-1.0
    root_neg = RAIL_Y-CURSOR_Y/2+1.0
    start_z = z+CURSOR_H-POINTER_T
    up = (cq.Workplane("XY").polyline([(-3.1,root_pos),(3.1,root_pos),(0,READOUT_TIP_Y)]).close().extrude(POINTER_T).translate((0,0,start_z)))
    down = (cq.Workplane("XY").polyline([(-4.1,root_neg),(4.1,root_neg),(0,SIGHT_TIP_Y)]).close().extrude(POINTER_T).translate((0,0,start_z)))
    return p.union(up).union(down)

def parts():
    return {"station-base": base(), "dual-pointer-cursor": cursor()}

def blockout_parts():
    return [base(blank=True), cursor(blank=True)]

def main():
    out=Path(__file__).resolve().parent
    for name, part in parts().items():
        shape=part.val()
        assert shape.isValid() and len(shape.Solids())==1, name
        cq.exporters.export(part,str(out/f"{name}.step"))
        cq.exporters.export(part,str(out/f"{name}.stl"),tolerance=0.075,angularTolerance=0.12)
        step=cq.importers.importStep(str(out/f"{name}.step")).val()
        assert step.isValid() and len(step.Solids())==1 and abs(step.Volume()-shape.Volume())<1e-4, name

if __name__=="__main__":
    main()
