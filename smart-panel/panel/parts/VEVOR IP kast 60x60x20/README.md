# VEVOR IP kast 60x60x20

Model of the robot cabinet: VEVOR steel enclosure 60 x 60 x 20 cm, IP66, SKU DQXJSTCFS60X60X20V0
([product page](https://www.vevor.nl/category-c_10000/product-p_010590231787)). There was no model on GrabCAD, so this
one is built from the VEVOR specifications and photos.

`make_vevor_ip_kast.py` holds all dimensions and writes the `.FCStd`, `.step` and `.stl` (not in git) next to itself:

```powershell
& "C:\Program Files\FreeCAD 1.1\bin\python.exe" make_vevor_ip_kast.py
```

`robot Bruut/freecad/build_agbot.py` loads the same script to put two cabinets on the robot, so keep the folder and
file name. The cabinet stands on `robot Bruut/openscad/parts/cabinet_leg.scad`.

- **From VEVOR** (`[S]` in the script): outer size, 1.5 mm sheet, mounting plate 550 x 550 x 2 mm, inner depth 166.5 mm.
- The floor plate goes in from below, into a recessed rim, flush with the underside. Nothing may cover it.
- **Measured on the real cabinet** (`[M]`): floor plate 445 x 150 mm, holes 10 mm from its edge, rim 20 mm wide
  (opening 405 x 110 mm). Hole pitch 100 mm and corner radius 25 mm come from photos.
- **Estimated from photos** (`[G]`): holes in the back and their plugs, depth of the recess, studs of the mounting plate, space
  behind the plate, hinges and locks. Measure these on the real cabinet before drilling.
- `../../README.md` gives 550 x 565 mm as measured inside the panel, VEVOR gives 550 x 550 mm for the plate.
  Not checked yet which of the two is the plate.
