"""Stickers van de robot: dit is de enige plek waar het ontwerp staat.

Aanpassen en daarna run_in_freecad.py draaien: het model en de snijbestanden in stickers/*.svg worden bijgewerkt.
Alles uit: SHOW = False. Een enkele sticker uit: "on": False. Nieuwe sticker: een blok toevoegen aan STICKERS.
"""
import os

import FreeCAD as App
import Part
from FreeCAD import Vector as V

SHOW = True

BLACK = "#000000"
EMERALD = "#50C878"   # emerald green

FOLDER = os.path.dirname(os.path.abspath(__file__))
SVG_FOLDER = os.path.join(FOLDER, "stickers")
FONT = "BebasKai.ttf"
THICK = 0.2   # dikte van de folie in het model

# width = breedte van de hele tekst in mm (de hoogte volgt uit het lettertype)
# x = midden van de tekst uit het midden van de deur (+ = rechts), top = bovenkant letters onder de bovenrand
# doors: "L" en/of "R" = linker en rechter schakelkast
STICKERS = [
    {
        "name": "openagbot_bruut",
        "on": True,
        "text": [("OpenAgbot ", BLACK), ("Bruut", EMERALD)],
        "width": 440.0,   # blijft tussen de sloten (hart 248 uit het midden)
        "x": 0.0,
        "top": 45.0,
        "doors": ("L", "R"),
    },
]


def font_path():
    for folder in (os.path.join(os.environ.get("LOCALAPPDATA", ""), "Microsoft", "Windows", "Fonts"),
                   os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts"), FOLDER):
        path = os.path.join(folder, FONT)
        if os.path.isfile(path):
            return path
    return None


def letters(sticker):
    """[(face, kleur)] plat in XY, links op x = 0, onderkant op y = 0, breedte = sticker["width"]."""
    text = "".join(part for part, _ in sticker["text"])
    colors = [color for part, color in sticker["text"] for _ in part]
    found = [(Part.makeFace(wires, "Part::FaceMakerBullseye"), color)
             for wires, color in zip(Part.makeWireString(text, font_path(), 100.0, 0.0), colors) if wires]
    bb = Part.makeCompound([face for face, _ in found]).BoundBox
    m = App.Matrix()
    m.move(V(-bb.XMin, -bb.YMin, 0))
    k = sticker["width"] / bb.XLength
    m.scale(k, k, 1.0)
    return [(face.transformGeometry(m), color) for face, color in found]


def write_svg(sticker, faces):
    """Snijbestand op ware grootte, een groep per kleur folie."""
    bb = Part.makeCompound([face for face, _ in faces]).BoundBox
    groups = {}
    for face, color in faces:
        for wire in (w for f in face.Faces for w in f.Wires):
            points = wire.discretize(Deflection=0.02)
            groups.setdefault(color, []).append(
                "M" + "L".join("%.3f %.3f" % (p.x, bb.YMax - p.y) for p in points) + "Z")
    paths = "".join('  <path fill="%s" fill-rule="evenodd" d="%s"/>\n' % (color, "".join(d))
                    for color, d in groups.items())
    os.makedirs(SVG_FOLDER, exist_ok=True)
    with open(os.path.join(SVG_FOLDER, sticker["name"] + ".svg"), "w", encoding="utf-8", newline="\n") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n'
                '<svg xmlns="http://www.w3.org/2000/svg" width="%.3fmm" height="%.3fmm" viewBox="0 0 %.3f %.3f">\n'
                '%s</svg>\n' % (bb.XLength, bb.YLength, bb.XLength, bb.YLength, paths))


def _rgb(color):
    return tuple(int(color[i:i + 2], 16) / 255.0 for i in (1, 3, 5))


def add_to_door(doc, door, tag, front_y, door_top):
    """Plak de stickers op een deur. Deurvlak op y = front_y (naar -y), bovenrand op z = door_top."""
    if not SHOW:
        return
    if font_path() is None:
        App.Console.PrintWarning("Stickers overgeslagen: lettertype %s niet gevonden\n" % FONT)
        return
    for sticker in STICKERS:
        if not sticker["on"] or tag not in sticker["doors"]:
            continue
        faces = letters(sticker)
        write_svg(sticker, faces)
        height = Part.makeCompound([face for face, _ in faces]).BoundBox.YMax
        pos = App.Placement(V(sticker["x"] - sticker["width"] / 2.0, front_y, door_top - sticker["top"] - height),
                            App.Rotation(V(1, 0, 0), 90))   # plat XY -> tegen de deur
        for color in dict.fromkeys(c for _, c in faces):
            shape = Part.makeCompound([face.extrude(V(0, 0, THICK)) for face, c in faces if c == color])
            shape.Placement = pos
            name = "sticker_%s_%s_%s" % (sticker["name"], color.lstrip("#"), tag)
            obj = doc.addObject("Part::Feature", name)
            obj.Label = name
            obj.Shape = shape
            door.addObject(obj)
            if obj.ViewObject is not None:
                obj.ViewObject.ShapeColor = _rgb(color)
                obj.ViewObject.LineColor = _rgb(color)
                obj.ViewObject.DisplayMode = "Shaded"


def set_visible(visible, doc=None):
    """Stickers even verbergen of tonen zonder opnieuw te bouwen."""
    doc = doc or App.getDocument("Bruut_OpenAgbot")
    for obj in doc.Objects:
        if obj.Name.startswith("sticker_"):
            obj.ViewObject.Visibility = visible
