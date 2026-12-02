# Linovision 5-port PoE switch DIN rail clip

DIN rail clip for the Linovision 5-port full gigabit PoE switch (DC 12/24/48 V input). The switch stands upright on
the rail and is screwed on **from the rail side**: 2x M3 go from the back through the clip into the switch, then the
whole thing clicks onto the rail. No heat inserts.

## Files

| File | What it is |
| --- | --- |
| `README.md` | this file (committed) |
| `linovision.txt` | product link and the measured hole pattern (committed) |
| `make_linovision_din_clip.py` | FreeCAD script that builds and checks the clip (committed). Needs `../Din rail clip/dins_clip_m4_insert.step` |
| `linovision_din_clip.step` / `.stl` | the clip, ready to print (60 x 16 x 32 mm, 17.2 cm3), built by the script (not committed) |

## Design

From `linovision.txt`: 2 holes in the switch, 20 mm centre to centre, for M3. Upright means the 20 mm runs
**across the rail** (x, vertical on the panel).

Based on the profile of `../Din rail clip/dins_clip_m4_insert.step` (60 x 16 mm), extruded to **32 mm along the
rail**. The hooks, the spring and the release lip are unchanged. The centre is changed:

- The two legs of the original (x = ±8.3..12.2, 6 mm deep into the rail channel) and the cavity between them are
  replaced by a **solid centre block that ends at y = -3**, 1 mm into the channel. Under it is 5.5 mm of free space
  above the bottom of the rail for the heads of the screws that hold the rail. The legs could not stay as guides: the
  counterbore for a head at x = ±10 cuts away their outer face anyway. The hooks keep the clip in place sideways.
- **2 through holes Ø3.4 with a Ø6 counterbore from the rail side.** The head sits at y = 3, above the plane of the
  rail flange (y = -2), so it never touches the wall of the rail channel. There is 5 mm of material under the head.
- The hole pattern is **shifted 1 mm towards the spring side**: x = -11 and +9 (pitch 20). On the right, next to the
  counterbore, is a narrow column of the fixed hook (x = 12.3). The shift keeps the counterbore 0.3 mm away from it.
  The switch sits 1 mm off-centre on the clip.
- The script checks, for each hole:
  - a free Ø5.5 path for head and hex key from the rail side;
  - full support under the head and no overlap between head and rail;
  - no thin sliver left next to the counterbore.

  It also checks the clip against a TS35 x 7.5 rail model. That model is placed the way the original profile grips it,
  and the original has 0 mm³ overlap with it, the same as the new clip.
- `TOP_EXTRA` (default 0, allowed up to 10 mm) adds a plate on top. The screws get that much longer.

## Hardware

- 2x M3 hex socket bolt, length 5 mm + thread depth in the switch (for example M3x8 with 3 mm into the switch).
  Check the thread depth in the switch first: a bolt that is too long can hit the PCB.

## Mounting

1. Hold the clip against the back of the switch, holes over the switch's holes. The release lip (x = -30) points
   to the side you want to reach it from.
2. Screw both M3 bolts in from the rail side, into the two counterbores.
3. Click the clip onto the rail.

## Printing

- Print like the other clips: profile flat on the bed, 32 mm tall. The holes are horizontal in that orientation.
- PETG or ASA is recommended over PLA.

## Rebuilding

```
"C:/Program Files/FreeCAD 1.1/bin/FreeCADCmd.exe" -c "exec(open(r'make_linovision_din_clip.py').read())"
```
