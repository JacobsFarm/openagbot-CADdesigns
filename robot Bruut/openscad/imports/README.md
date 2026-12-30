# Imports

Third-party models that the OpenSCAD files import. **The models are not in git**, only the links to get them.
Download them yourself and save them in this folder under the exact STL name from the table. The `.scad` files look for
that name, so another name means the part stays empty in the preview.

| STL name (exact) | Part | Where to get it | Used by |
| --- | --- | --- | --- |
| `hubmotor_quinder.stl` | Quinder 48 V hub motor | Ask the importer of your hub motor, no public download | `assemblies/wheel_unit_asm.scad` |
| `hubmotor_quinder_ring_left.stl` | Ring on the left of the hub motor axle | Same as the hub motor | `assemblies/wheel_unit_asm.scad` |
| `hubmotor_quinder_ring_right.stl` | Ring on the right of the hub motor axle | Same as the hub motor | `assemblies/wheel_unit_asm.scad` |
| `wheelbarrow_wheel_4.8_4.00-8.stl` | Complete wheelbarrow wheel 4.80/4.00-8 (caster wheel) | <https://grabcad.com/library/wheelbarrow-wheel-4-80-4-00-8-1> | `assemblies/caster_wheel_asm.scad` |
| `tire_4.8_4.00-8.stl` | Only the tyre of that same wheel | Same download, export only the tyre | `assemblies/wheel_unit_asm.scad` |
| `Nema34 5_1 Reducer.stl` | PX86 planetary gearbox 5:1 for a NEMA34 motor | <https://grabcad.com/library/nema-34-gearbox-reducer-1> | `templates/reducer_holes_template.scad` |
| `UCFL-207.stl` | Two-bolt flange bearing, 35 mm bore, bolt holes 130 mm apart | <https://grabcad.com/library/yatak-uniteleri-1> (one file with several sizes, the script picks UCFL207) | Reference for `parts/stepper_motor_axle.scad` and `parts/plate_stepper_motor.scad`, not imported yet |
| `nema34_34hs59_closed_loop.stl` | NEMA34 closed loop motor 34HS59-6004D-E1000, 12 Nm, 14 mm shaft. Same class as the 86HB12N on the robot, body length can differ | <https://grabcad.com/library/nema-34-34hs59-6004d-e1000-closed-loop-motor-1> | Reference, not imported yet |
| `jaw_coupling_d45l66_16x20.stl` | Jaw coupling D45 L66 between the PX86 shaft (16 mm) and the kingpin (20 mm), 5 mm keyways. Hub depth, jaws and screws are estimated | <https://grabcad.com/library/jaw-coupling-d45-l66-16-x-20-mm-bore-with-5-mm-keyway-1> | Reference for `parts/stepper_motor_axle.scad`, not imported yet |
| `jaw_coupling_d20l25_5x8.stl` | Jaw coupling D20 L25, bores 5 and 8 mm. Does not fit the 20 mm steering shaft or the 16 mm gearbox shaft | <https://grabcad.com/library/jaw-coupling-d20l25-with-5-mm-and-8-mm-bores-1> | Reference, not imported yet |
| `AS-ANT3B-BUDSUR-L1L2L5-25SMA-00-R00.step` | ArduSimple Budget Survey Tripleband GNSS antenna, 5/8"-11 TPI thread. STEP file, no conversion needed | <https://www.ardusimple.nl/wp-content/uploads/2024/08/AS-ANT3B-BUDSUR-L1L2L5-25SMA-00-R00.step> ([product page](https://www.ardusimple.nl/product/budget-survey-tripleband-gnss-antenna-ip66/)) | `../../freecad/build_agbot.py` |
| `inductive_Sensor_NPN_5-36V` (optional) | Inductive proximity sensor, 56.8 mm long, thread size not stated on the page. STEP/STL, needs a GrabCAD login | <https://grabcad.com/library/inductive-proximity-sensor-npn-5-36v-1> | Not used yet, `../../freecad` draws its own simple M8 sensor |

GrabCAD asks for a free account. Dimensions of the bearing are also on the
[Timken UCFL207 page](https://cad.timken.com/item/u-series---two-bolt-flanged-mounted-bearings--ucfl/ucfl-two-bolt-flange-units/ucfl207).

## From STEP to the right STL name

The GrabCAD downloads are STEP files and OpenSCAD can not read those. `step_to_stl.py` converts one and saves it here
under the right name. Run it with the Python that ships with FreeCAD, from this folder:

```powershell
& "C:\Program Files\FreeCAD 1.1\bin\python.exe" step_to_stl.py "C:\path\to\Nema34 5_1 Reducer STEP.step" "Nema34 5_1 Reducer.stl"
```

The script only accepts the names from the table and never overwrites an existing STL. It checks the size, and if the
file holds several models it picks the right one, turns it and moves it to the expected position. If nothing fits, it
writes nothing and lists the sizes it found.

Tested with the GrabCAD downloads of the gearbox, bearing, motor and coupling. Not tested with the wheel and the tyre.

## For AI assistants

1. Check which STL names from the table are missing in this folder.
2. Give the user the link, or download it only if the user agrees. Do not log in for the user.
3. Convert it with `step_to_stl.py` to the exact name from the table. Do not rename the files in the `.scad` code.
4. Never commit the models. `.gitignore` keeps everything in this folder out of git except this README and the script.
   New import: add a row to the table and a line to `MODELS` in `step_to_stl.py`.
