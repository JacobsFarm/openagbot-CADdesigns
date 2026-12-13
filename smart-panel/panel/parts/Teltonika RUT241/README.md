# Teltonika RUT241 / RUT240 DIN rail holder

Two printed parts that hang the router flat against the panel: **antennas up, 2x LAN/WAN and power down**. The DIN
clip runs over the full width of the holder (106 mm along the rail).

## Files

| File | What it is |
| --- | --- |
| `Teltonika RUT240.step` | router model; the RUT241 has the same housing |
| `make_rut241_din_holder.py` | FreeCAD script that builds, exports and checks both parts. Needs `../Din rail clip/dins_clip_m4_insert.step` |
| `rut241_din_base.step` / `.stl` | clip + floor, ready to print (87 x 27 x 106 mm, 108 cm3) |
| `rut241_din_cover.step` / `.stl` | cover with mirror, ready to print (97 x 106 x 27 mm, 30 cm3) |
| `rut241_din_holder.FCStd`, `rut241_din_holder_preview.png` | assembly with router and rail |

Only this README and the script are committed; the other files are ignored by git.

## Design

- **Router orientation**: the bottom of the router (label side) faces you. The LEDs and the RJ45 latches are then at the
  front, with the plugs behind them.
- **LED mirror**: all LEDs are on the port panel, so they shine down. A 45° surface on the cover reflects power,
  2G/3G/4G and the 5 signal LEDs to the front. Stick mirror film (about 32 x 14 mm) or a piece of aluminium tape on it;
  bare plastic only shows a vague glow. The LAN and WAN LEDs are only visible from below.
- **Label window** of 62 x 50 mm, also for cooling, and slots in the side walls.
- **Clip**: the standard profile. The fixed hook and the spring hook touch the rail over the full width. The spring
  blades have windows, 4 x 12 mm is left; a solid 106 mm spring would be too stiff to click on. Change `BLADE_W` to tune.
- **Release tab** under the spring: hook a screwdriver in the Ø7 hole and pull down.
- The cover clamps the router with 0.2 mm preload (`PRELOAD`).

The script checks for overlap with the router, the rail, the plugs and the antenna nuts (all 0 mm³), and that the light
path of the LEDs is free. The plug sizes and LED positions are estimates (LEDs read from the Teltonika drawing).

## Hardware

- 4x M4 heat insert in the base: hole Ø5.8, 9 mm deep
- 4x **M4x16** hex socket bolt (Ø4.5 hole in the cover, 9 mm under the head, 7 mm into the insert). M4x20 and M4x25 are too long
- mirror film or aluminium tape

## Assembly

1. Press the inserts into the base. Stick the film on the mirror.
2. Put the router on the base, label to the front, antenna side at the high rim.
3. Put the cover on and tighten the 4 bolts.
4. Hook the top over the rail and click the bottom on. Then mount the antennas and plugs.

The SIM slot is behind the mirror: take the cover off to change the SIM.

## Printing

PETG or ASA. Both as exported, no supports: the base on its side (profile on the bed), the cover with its front on the bed.

## Rebuilding

```
"C:/Program Files/FreeCAD 1.1/bin/FreeCADCmd.exe" -c "exec(open(r'make_rut241_din_holder.py').read())"
```
