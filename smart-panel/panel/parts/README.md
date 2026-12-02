# parts

Component models that `../panel.scad` imports to check whether everything fits in the panel.

**Only our own sources are committed**: the `.scad` models, the `make_*.py` FreeCAD scripts and the READMEs (see
the `.gitignore` in the repo root). Manufacturer and third-party models (boards, drivers, cases, Printables
downloads) and every exported STL/STEP stay local: together they are well over 100 MB, and most are not ours to
publish. Copy the component models in yourself under the exact names below, or `panel.scad` cannot show the real
shapes (set `show_parts = false` to get plain blocks instead). The README in each subfolder says which files that
part needs and where they come from.

| File | Component | Used for | Bounding box (x, y, z mm) |
| --- | --- | --- | --- |
| `jetson_orin_nano_board.stl` | NVIDIA Jetson Orin Nano 8 GB dev kit | main computer | 103 x 90.9 x 34.8 |
| `hbs860h_driver.stl` | HBS860H closed-loop stepper driver | 4x, one per steering/wheel stepper | 150 x 108.9 x 54.5 |
| `vesc/vesc_classic.stl` | VESC Classic 100 V (including its wires) | 4x (2 or 4 depending on build) | 208 x 47.5 x 18.6 |
| `arduino_uno_r4_wifi.stl` | Arduino UNO R4 WiFi | 2x | 70.5 x 53.3 x 14.5 |
| `usb2can_innomaker.stl` | Innomaker USB2CAN converter | CAN bus to the VESCs | 31 x 56.5 x 16.6 |
| `simpleRTK2b_standin_x20d.stl` | ArduSimple simpleRTK2B | **stand-in** for the ZED-X20D RTK board | 80 x 80.2 x 11.5 |
| `hoofdschakelaar_aan_uit.stl` | on/off switch | **guess** for the main switch | 33 x 20 x 45 |

The bounding boxes are those of the STL as exported, before `panel.scad` rotates a part. The VESC box includes the
three wires that stick out of one short end.

## Printed brackets

- `vesc/vesc_mount_plate.scad`: plate for 4 VESC Classics side by side (248 x 117.8 x 10 mm, `n_vesc` sets the
  count). Bolts to the cabinet backplate with 4x M5, two between VESC 1-2 and two between VESC 3-4, each with a
  Ø16 x 1.3 mm recess for the washer. Each VESC lies flat on it and screws on with 2x M3 into heat inserts (Ø4.1
  holes straight through). The two M5 strips also have 3x M4 insert holes each (Ø4.8, at y = -25, 0, 25) to mount something on top later. The hole pattern (93.7 x 41.4 mm, diagonal corners) is measured from `vesc_classic.stl`.
  Set `show_vesc = true` to preview the VESCs on it in OpenSCAD.

- `vesc/make_vesc_din_clip.py`: one-piece DIN rail holder for one VESC Classic (106.8 x 25 x 53.5 mm, 63.2 cm3),
  built with FreeCAD from the profile of `Din rail clip/dins_clip_m4_insert.step`. The VESC stands with its length
  across the rail (vertical on the panel, wires up or down) and lies flat on a 6 mm plate on top of the clip. It
  screws on with 2x M3 into heat inserts (Ø4.1 holes straight through the plate, drilled on both diagonals so either
  hole layout fits). A 3 x 3 mm rim at both short ends holds the VESC between them with 0.5 mm play per side
  (100.8 mm inside); the wires leave the case 1.15 mm above the rim. Along the rail the holder is 3 mm wider than the
  VESC on each side (53.5 mm), so VESCs on neighbouring holders sit 6 mm apart. The script checks the fit against
  `vesc/vesc_classic.stl` when it is there. See `vesc/README.md` for both VESC versions, the files and how to
  rebuild them.

- `Jetson orin nano 8gb dev kit/jetson_orin_nano_din_carrier.scad`: base + vented lid for the Jetson Orin Nano dev
  kit (127 x 114.5 x 48.9 mm), with an air chamber under the PCB that vents at the port side. A 52 mm wide DIN clip (`make_jetson_din_clip.py`) bolts under the base with 4x M4x10,
  the lid (or a simpler U-shaped clamp bracket without hood) bolts on with 4x M4x10 and clamps the dev kit by its foot rim. See the README in that folder.

- `waveshare HUB-4U/make_waveshare_din_clip.py`: one-piece DIN clip for the Waveshare USB-HUB-4U (60 x 20 x 90 mm).
  The hub hangs on its side, USB-A ports down, and bolts onto the top of the clip with 4x M3 into heat inserts
  (Ø4.1, at ±12.35 across x ±39.5 along the rail, matching the slots in the hub flange). See the README in that folder.

- `linovision/make_linovision_din_clip.py`: DIN clip for the Linovision 5-port PoE switch (60 x 16 x 32 mm). The
  switch stands upright and is screwed on from the rail side with 2x M3 (20 mm apart across the rail) into
  counterbores in a solid centre block that replaces the legs of the original profile, then clicked onto the rail. See the README in that folder.

## Adding a part

1. Put the STL here and add a row to the table above (it stays local, git ignores it).
2. Measure its bounding box and minimum corner (the part's offset from the origin).
3. Add a line to the `parts` list in `../panel.scad`.
