# BMET CAD Portfolio

Fifteen CAD projects for biomedical engineering technology bench work, with dimensions in millimeters. These are educational CAD concepts, not validated medical devices, clinical tools, or load-rated parts.

## Original Bench CAD Projects (01–05)

![Five BMET CAD concepts](preview.png)

| Project | Skills on display | Suggested bench check |
|---|---|---|
| [01 · Prosthetic test cradle](01-prosthetic-test-cradle/) | V-groove, clearance, mounting pattern | Compare how repeatably a dummy tube returns to position. |
| [02 · Load cell mount](02-load-cell-mount/) | Sensor clearance and fixed-end mounting | Match the bolt pattern to a real datasheet and check for moving-end interference. |
| [03 · Sensor enclosure](03-sensor-enclosure/) | Two-part design, fastener alignment, cable opening | Check lid alignment, pilot fit, and connector clearance. |
| [04 · Bench cable comb](04-bench-cable-comb/) | Diameter selection and repeated cutouts | Compare measured cable diameters with seating depth. |
| [05 · Tubing bend jig](05-tubing-bend-jig/) | Radius-driven design and repeatable setup | Compare flattening of scrap tubing at three bend radii. |

## Project reports

- [Prosthetic Test Cradle](01-prosthetic-test-cradle/project-report.pdf)
- [Load Cell Mount](02-load-cell-mount/project-report.pdf)
- [Sensor Enclosure](03-sensor-enclosure/project-report.pdf)
- [Bench Cable Comb](04-bench-cable-comb/project-report.pdf)
- [Tubing Bend Jig](05-tubing-bend-jig/project-report.pdf)

## Arm Joint CAD Series (06–10)

[Browse the arm-joint series](arm-joint-series/) or jump straight to a report.

| Project | One-page report |
|---|---|
| [06 Shoulder Two-Axis Gimbal Demonstrator](arm-joint-series/06-shoulder-gimbal/) | [PDF](arm-joint-series/06-shoulder-gimbal/project-report.pdf) |
| [07 Elbow Flexion Stop Hinge](arm-joint-series/07-elbow-stop-hinge/) | [PDF](arm-joint-series/07-elbow-stop-hinge/project-report.pdf) |
| [08 Forearm Rotation Indexer](arm-joint-series/08-forearm-rotation-indexer/) | [PDF](arm-joint-series/08-forearm-rotation-indexer/project-report.pdf) |
| [09 Wrist Angle Measurement Jig](arm-joint-series/09-wrist-angle-jig/) | [PDF](arm-joint-series/09-wrist-angle-jig/project-report.pdf) |
| [10 Finger Linkage Demonstrator](arm-joint-series/10-finger-linkage/) | [PDF](arm-joint-series/10-finger-linkage/project-report.pdf) |

## Leg Joint CAD Series (11–15)

[Browse the leg-joint series](leg-joint-series/) for tabletop demonstrations inspired by the prosthetic-leg prototype.

| Project | One-page report |
|---|---|
| [11 Hip Abduction Alignment Stand](leg-joint-series/11-hip-alignment-stand/) | [PDF](leg-joint-series/11-hip-alignment-stand/project-report.pdf) |
| [12 Knee Tracking Demonstrator](leg-joint-series/12-knee-tracking-demo/) | [PDF](leg-joint-series/12-knee-tracking-demo/project-report.pdf) |
| [13 Ankle Pitch Wedge Set](leg-joint-series/13-ankle-pitch-wedges/) | [PDF](leg-joint-series/13-ankle-pitch-wedges/project-report.pdf) |
| [14 Heel-to-Toe Rocker Demonstrator](leg-joint-series/14-heel-toe-rocker/) | [PDF](leg-joint-series/14-heel-toe-rocker/project-report.pdf) |
| [15 Pylon Offset Measurement Jig](leg-joint-series/15-pylon-offset-jig/) | [PDF](leg-joint-series/15-pylon-offset-jig/project-report.pdf) |

## Open or edit

- **STEP:** Exact solid geometry (in millimeters). Open in SOLIDWORKS, Fusion, Inventor, or FreeCAD. An imported STEP body does not contain a native feature tree.
- **STL:** Triangulated geometry for a slicer or browser preview. STL is unitless; select **millimeters** on import.
- **model.py:** Editable CadQuery source. Dimensions are named at the top of each project. To rebuild the files with [CadQuery](https://github.com/CadQuery/cadquery):

      python -m venv .venv
      source .venv/bin/activate
      python -m pip install -r requirements.txt
      python build.py

The root build script rebuilds projects 01–05. For projects 06–15, see the README in each arm- or leg-joint project folder.

On Windows PowerShell, activate with `.venv\Scripts\Activate.ps1`. The CAD is complete; physical fabrication and testing have not been performed. No proprietary component geometry or confidential device data is included.

## Make the portfolio your own

These models were AI-assisted. Change at least one dimension based on a real measurement, rebuild the file, and log the reason and the result. In interviews or on a résumé, describe the design choices, measurements, and tests you personally performed. A suggested check is not a test result.
