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
| `UCFL-207.stl` | Two-bolt flange bearing, 35 mm bore, bolt holes 130 mm apart | <https://grabcad.com/library/yatak-uniteleri-1> (one file with several sizes, export only UCFL207) | Reference for `parts/stepper_motor_axle.scad` and `parts/plate_stepper_motor.scad`, not imported yet |

GrabCAD asks for a free account. Dimensions of the bearing are also on the
[Timken UCFL207 page](https://cad.timken.com/item/u-series---two-bolt-flanged-mounted-bearings--ucfl/ucfl-two-bolt-flange-units/ucfl207).

## From STEP to the right STL name

The GrabCAD downloads are STEP files and OpenSCAD can not read those. `step_to_stl.py` converts one and saves it here
under the right name. Run it with the Python that ships with FreeCAD, from this folder:

```powershell
& "C:\Program Files\FreeCAD 1.1\bin\python.exe" step_to_stl.py "C:\path\to\Nema34 5_1 Reducer STEP.step" "Nema34 5_1 Reducer.stl"
```

The script only accepts the names from the table, checks that the size fits the part, and never overwrites an existing
STL. If the size does not match, the file usually holds several parts: open it in FreeCAD, export only the part you
need as STEP, and run the script on that file.

## For AI assistants

1. Check which STL names from the table are missing in this folder.
2. Give the user the link, or download it only if the user agrees. Do not log in for the user.
3. Convert it with `step_to_stl.py` to the exact name from the table. Do not rename the files in the `.scad` code.
4. Never commit the models. `.gitignore` keeps everything in this folder out of git except this README and the script.
   New import: add a row to the table and a line to `MODELS` in `step_to_stl.py`.
