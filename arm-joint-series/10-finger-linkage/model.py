"""Finger linkage demonstrator: tabletop teaching CAD, not wearable.

Units are mm. Neutral exports share a common reference: first pivot is at
(0, 0), second at (38, 0). Link contacts and pin/head contacts are nominal;
manufacturing clearance is radial only. No retention/safety validation.
"""
from pathlib import Path
import cadquery as cq

ROOT_L = 54.0
ROOT_W = 32.0
ROOT_T = 6.0
ROOT_CENTER_X = -20.0
PAD_R = 7.0
PAD_H = 6.0
LINK_T = 6.0
PROXIMAL_CENTERS = 38.0
DISTAL_CENTERS = 25.0
EYE_R = 7.0
BORE_D = 6.4
PIN_D = 5.8
PIN_L = 11.5
HEAD_D = 10.0
HEAD_T = 2.0
MOUNT_D = 4.5

def cylinder(diameter, height, x=0.0, y=0.0, z=0.0):
    return cq.Workplane("XY").center(x, y).circle(diameter / 2).extrude(height).translate((0, 0, z))

def capsule(ctr_length, radius, thickness, z):
    return cq.Workplane("XY").center(ctr_length / 2, 0).slot2D(ctr_length + 2 * radius, 2 * radius).extrude(thickness).translate((0, 0, z))

def root():
    base = cq.Workplane("XY").center(ROOT_CENTER_X, 0).box(ROOT_L, ROOT_W, ROOT_T, centered=(True, True, False)).edges("|Z").fillet(2)
    pad = cylinder(2 * PAD_R, PAD_H, z=ROOT_T)
    result = base.union(pad).cut(cylinder(BORE_D, PAD_H, z=ROOT_T))
    for y in [-9, 9]:
        result = result.cut(cylinder(MOUNT_D, ROOT_T, -36, y))
    return result

def proximal():
    z = ROOT_T + PAD_H
    body = capsule(PROXIMAL_CENTERS, EYE_R, LINK_T, z)
    for x in [0, PROXIMAL_CENTERS]:
        body = body.cut(cylinder(BORE_D, LINK_T, x, z=z))
    return body

def distal():
    z = ROOT_T + PAD_H + LINK_T
    body = capsule(DISTAL_CENTERS, EYE_R, LINK_T, z).translate((PROXIMAL_CENTERS, 0, 0))
    return body.cut(cylinder(BORE_D, LINK_T, PROXIMAL_CENTERS, z=z))

def pin():
    shaft = cylinder(PIN_D, PIN_L)
    head = cylinder(HEAD_D, HEAD_T, z=PIN_L)
    return shaft.union(head).translate((0, 0, ROOT_T + PAD_H + LINK_T - PIN_L))

def parts():
    return {"bench-root": root(), "proximal-link": proximal(), "distal-link": distal(), "pivot-pin": pin()}

def posed_parts(a1: float = 20.0, a2: float = 35.0):
    """Return reference components at two independent counterclockwise angles."""
    p = parts()
    axis_low, axis_high = (0, 0, 0), (0, 0, 1)
    joint_low, joint_high = (PROXIMAL_CENTERS, 0, 0), (PROXIMAL_CENTERS, 0, 1)
    p["proximal-link"] = p["proximal-link"].rotate(axis_low, axis_high, a1)
    p["distal-link"] = p["distal-link"].rotate(joint_low, joint_high, a2).rotate(axis_low, axis_high, a1)
    p["second-pin"] = p["pivot-pin"].translate((PROXIMAL_CENTERS, 0, LINK_T)).rotate(axis_low, axis_high, a1)
    return p

def blockout():
    """Reconstructed early envelopes without bores or rounded ends."""
    base = cq.Workplane("XY").center(ROOT_CENTER_X, 0).box(ROOT_L, ROOT_W, ROOT_T, centered=(True, True, False))
    first = cq.Workplane("XY").center(PROXIMAL_CENTERS / 2, 0).box(PROXIMAL_CENTERS + 2 * EYE_R, 2 * EYE_R, LINK_T, centered=(True, True, False)).translate((0, 0, ROOT_T + PAD_H))
    tip = cq.Workplane("XY").center(PROXIMAL_CENTERS + DISTAL_CENTERS / 2, 0).box(DISTAL_CENTERS + 2 * EYE_R, 2 * EYE_R, LINK_T, centered=(True, True, False)).translate((0, 0, ROOT_T + PAD_H + LINK_T))
    return {"bench-root": base, "proximal-link": first, "distal-link": tip}

def main():
    out = Path(__file__).resolve().parent
    for name, part in parts().items():
        solid = part.val()
        assert solid.isValid() and len(solid.Solids()) == 1, name
        cq.exporters.export(part, str(out / f"{name}.step"))
        cq.exporters.export(part, str(out / f"{name}.stl"), tolerance=0.08, angularTolerance=0.12)
        check = cq.importers.importStep(str(out / f"{name}.step")).val()
        assert check.isValid() and len(check.Solids()) == 1, name
        assert abs(check.Volume() - solid.Volume()) < 1e-4, name

if __name__ == "__main__":
    main()
