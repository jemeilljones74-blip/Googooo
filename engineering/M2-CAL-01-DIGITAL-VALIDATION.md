# M2-CAL-01 — Digital Model Validation Record

**Article:** M2-CAL-01, Revision A-CONCEPT  
**Validation scope:** Parametric source syntax/render and exported mesh integrity  
**Status:** Digital checks passed; physical qualification not performed.

## Environment
- OpenSCAD: 2021.01
- Mesh inspection: trimesh in Python
- Units: millimetres

## Results
| Check | Result |
|---|---|
| OpenSCAD render | Passed; CGAL reported a simple 3D object |
| STL bounds | X: 100 mm; Y: 60 mm; Z: 8 mm |
| Connected solid components | 1 |
| Watertight mesh | Passed |
| Consistent face winding | Passed |
| Mid-plane section at Z = 4 mm | 7 closed contours |
| Contour interpretation | 1 exterior boundary + 6 distinct internal features |
| Mesh volume | Approximately 45,101.7 mm³ |

The six internal section contours correspond to four corner holes, the central hole and the obround slot. The initial centered-slot concept caused the slot to overlap the center hole; the concept model was revised to place the slot center at (0, 20) mm. The rerendered section now resolves the two features as separate contours.

## Limits
These checks validate only the current digital model and exported mesh. They do not verify fabricated dimensions, tolerances, material, process, structural capacity, fatigue, safety or regulatory compliance. No physical article was fabricated or inspected. This record does not authorize manufacture or establish qualification.

## Source identity
SHA-256 of M2-CAL-01.scad:
c942bf9690b2a41a9df6eb6239aee2e98084fa092b165891462c84e607f7d421
