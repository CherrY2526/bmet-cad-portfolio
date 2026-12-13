# 03 · Sensor Enclosure

Two parts for a low-voltage bench sensor: a hollow body and a flush screw lid. The side opening is for a lead or small connector.

- **Body:** 84 × 56 × 24 mm; 3 mm wall and floor; 12 × 8 mm side port with R1.5 mm corners (Rev B). The opening is not strain relief.
- **Lid:** 84 × 56 × 3 mm with four Ø3.4 mm clearance holes on a 72 × 44 mm pattern. Body posts use the same pattern with Ø2.6 mm plain pilot holes. Threads are not modeled.
- **Try next:** Measure the connector, choose hardware for the print material, and print a small pilot-hole coupon first. Then check flush seating, hole alignment, and clearance with cables connected. Orient the body open-side up; check your slicer’s support or bridging recommendation for the port.
- **Limit:** No sealing, electrical safety, or thermal rating; do not use with mains voltage.

## Portfolio documentation

- Model revision B: Rounded the side port to R1.5 while preserving its nominal width and height. The port does not provide strain relief.
- Open `hero.png` for the finished isometric view, `design-process.png` for a reconstructed block-out comparison, and `technical-drawing.pdf` for dimensioned orthographic views, nominal features, and a proposed unverified inspection target.
- Open the STEP in a solid modeler, or change the named dimensions in `model.py` with CadQuery. STEP does not preserve the script as a feature tree.
- `geometry-checks.json` records digital solid and mesh checks, not manufacturing or performance evidence.

## Documentation

- [One-page project report](project-report.pdf)
- [Full-size technical drawing](technical-drawing.pdf)
