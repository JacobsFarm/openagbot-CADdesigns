"""VEVOR schakelkast 60 x 60 x 20 cm, IP66, SKU DQXJSTCFS60X60X20V0. Alle maten in mm.

Draaien: "C:/Program Files/FreeCAD 1.1/bin/python.exe" make_vevor_ip_kast.py
Schrijft FCStd, STEP en STL naast dit bestand.

Assen als in het robotmodel (robot Bruut/freecad): x = rechts, z = omhoog. De rug ligt op y = 0, de deur wijst
naar -y. Oorsprong = midden van de onderrand van de rug.

In het robotmodel gebruiken: zet dit bestand naast build_agbot.py en roep make_parts() aan. Die geeft
{"body": {naam: (shape, kleur)}, "door": {naam: (shape, kleur)}} en heeft geen FreeCAD-venster nodig.

[S] = opgave van VEVOR, [M] = gemeten aan de echte kast, [G] = geschat vanaf foto's: nameten voordat je er iets op boort of maakt.
"""
import os
from pathlib import Path

import FreeCAD
import Part

V = FreeCAD.Vector

# --- buitenmaten en plaatwerk ---
WIDTH = 600.0            # [S]
HEIGHT = 600.0           # [S]
DEPTH = 200.0            # [S] inclusief deur
SHEET = 1.5              # [S] binnenmaat 597 x 597
DOOR_DEPTH = 20.0        # [G] diepte van de deurbak
DOOR_GAP = 1.5           # [G] naad tussen deurrand en kast
CORNER_R = 3.0           # [G]
FLANGE = 22.0            # [G] omgezette rand rond de opening, opening 556 x 556
LIP = 10.0               # [G] opstaande rand waar de pakking op drukt

# --- montageplaat ---
PLATE = 550.0            # [S]
PLATE_T = 2.0            # [S]
CLEAR_DEPTH = 166.5      # [S] binnendiepte; hier opgevat als montageplaat -> binnenkant deur
PLATE_NOTCH = 20.0       # [G] hoekuitsparing
PLATE_STUD = 246.0       # [G] hart kast -> draadeind M8, in x en z
PLATE_HOLE = 228.0       # [G] extra gaten naast het draadeind
PLATE_HOLE_D = 7.0       # [G]

# --- bevestigingsgaten in de rug ---
BACK_HOLE = 260.0        # [G] foto van de echte kast, hart kast -> gat, in x en z
BACK_HOLE_D = 10.0       # [G]
BACK_PLUG_D = 16.0       # [G] kop van het afsluitplugje
BACK_PLUG_H = 3.0        # [G]

# --- kabelinvoer in de bodem ---
GLAND_L, GLAND_W = 445.0, 150.0                   # [M] losse plaat
GLAND_T = 1.5                                     # [G]
GLAND_R = 25.0                                    # [M] hoekradius, uit de foto
GLAND_RIM = 20.0                                  # [M] breedte van de rand waar de plaat op ligt
GLAND_OPEN_L, GLAND_OPEN_W = GLAND_L - 2 * GLAND_RIM, GLAND_W - 2 * GLAND_RIM     # opening 405 x 110
GLAND_HOLE_EDGE = 10.0                            # [M] hart gat -> rand van de plaat
GLAND_DEPTH = 89.0                                # [G] hart van de plaat vanaf de rug
GLAND_GASKET = 2.0                                # [G] ingedrukt
GLAND_CLEAR = 1.0                                 # [G] speling rond de plaat
GLAND_RECESS = GLAND_T + GLAND_GASKET             # plaat valt van onderen in een verdiepte rand, gelijk met de bodem
GLAND_HOLE_D = 5.5                                # [M]
GLAND_HOLES = [(x, sy * (GLAND_W / 2 - GLAND_HOLE_EDGE)) for x in (-150.0, -50.0, 50.0, 150.0) for sy in (-1, 1)] + [
    (sx * (GLAND_L / 2 - GLAND_HOLE_EDGE), 0.0) for sx in (-1, 1)]                # [M] steek 100 uit de foto

# --- deur ---
HINGE_Y = 168.0          # [G] hart kast -> scharnier, boven en onder
HINGE_L = 70.0           # [G]
HINGE_D = 8.0            # [G]
LOCK_X = 248.0           # [G] hart kast -> slot, uit de foto van de echte kast
LOCK_Y = 200.0           # [G] idem
CAM_L = 42.0             # [G]

COLORS = {
    "ral7035": (0.80, 0.82, 0.80), "zinc": (0.66, 0.68, 0.71), "steel": (0.82, 0.84, 0.87),
    "rubber": (0.07, 0.07, 0.07), "white": (0.95, 0.95, 0.94),
}

# Afgeleid. Lokaal bouwen: x = rechts, y = omhoog, z = van rug naar deur, met het hart van de kast op x = y = 0
BODY_D = DEPTH - DOOR_DEPTH - DOOR_GAP
FRONT_IN = DEPTH - SHEET
PLATE_FRONT = FRONT_IN - CLEAR_DEPTH
PLATE_BACK = PLATE_FRONT - PLATE_T
HALF_OPEN = WIDTH / 2 - FLANGE
HINGE_AXIS = (-WIDTH / 2, BODY_D + DOOR_GAP / 2)


def box(w, h, d, z=0.0, x=0.0, y=0.0):
    return Part.makeBox(w, h, d, V(x - w / 2, y - h / 2, z))


def rounded(w, h, d, r, z=0.0, x=0.0, y=0.0):
    b = box(w, h, d, z, x, y)
    return b.makeFillet(r, [e for e in b.Edges if abs(e.tangentAt(e.FirstParameter).z) > 0.99])


def cyl(d, length, x, y, z):
    return Part.makeCylinder(d / 2, length, V(x, y, z))


def hexagon(af, length, x, y, z):
    pts = [V(x, y, z) + FreeCAD.Rotation(V(0, 0, 1), 60 * i).multVec(V(af / 3 ** 0.5, 0, 0)) for i in range(7)]
    return Part.Face(Part.makePolygon(pts)).extrude(V(0, 0, length))


def corners(a, b=None):
    b = a if b is None else b
    return [(sx * a, sy * b) for sx in (-1, 1) for sy in (-1, 1)]


def gland(shape):
    """Van een plat vlak (z = omhoog) naar de bodem van de kast, op de binnenkant van de bodemplaat."""
    shape = shape.copy()
    shape.rotate(V(0, 0, 0), V(1, 0, 0), -90)
    shape.translate(V(0, -HEIGHT / 2 + SHEET, GLAND_DEPTH))
    return shape


def hinge_axis_cyl(d, length, y):
    return Part.makeCylinder(d / 2, length, V(HINGE_AXIS[0], y - length / 2, HINGE_AXIS[1]), V(0, 1, 0))


def gland_recess(grow, z0, z1):
    """Blok ter grootte van de plaat plus speling, in het vlak van de bodem (z = 0 is de binnenkant)."""
    d = 2 * (GLAND_CLEAR + grow)
    return gland(rounded(GLAND_L + d, GLAND_W + d, z1 - z0, GLAND_R + d / 2, z0))


def body_shell(floor_holes=()):
    b = rounded(WIDTH, HEIGHT, BODY_D, CORNER_R)
    b = b.cut(rounded(WIDTH - 2 * SHEET, HEIGHT - 2 * SHEET, BODY_D - 2 * SHEET, CORNER_R - SHEET, SHEET))
    b = b.cut(box(2 * HALF_OPEN, 2 * HALF_OPEN, 3 * SHEET, BODY_D - 2 * SHEET))
    lip = box(2 * HALF_OPEN, 2 * HALF_OPEN, LIP + SHEET, BODY_D - SHEET)
    b = b.fuse(lip.cut(box(2 * (HALF_OPEN - SHEET), 2 * (HALF_OPEN - SHEET), 2 * LIP + SHEET, BODY_D - 2 * SHEET)))
    # gesloten kom achter elk scharnier, zodat de kast daar dicht blijft
    for sy in (-1, 1):
        b = b.fuse(box(10, HINGE_L + 6, 10, BODY_D - 10, -WIDTH / 2 + 5 + SHEET / 2, sy * HINGE_Y))
    b = b.fuse(gland_recess(SHEET, -SHEET, GLAND_RECESS))
    cuts = [hinge_axis_cyl(HINGE_D + 1, HINGE_L + 2, sy * HINGE_Y) for sy in (-1, 1)]
    cuts.append(gland_recess(0, -2 * SHEET, GLAND_RECESS - SHEET))
    cuts += [gland(cyl(GLAND_HOLE_D, 3 * GLAND_RECESS, x, y, -GLAND_RECESS)) for x, y in GLAND_HOLES]
    cuts += [cyl(BACK_HOLE_D, 3 * SHEET, x, y, -SHEET) for x, y in corners(BACK_HOLE)]
    cuts.append(gland(box(GLAND_OPEN_L, GLAND_OPEN_W, 6 * SHEET, -3 * SHEET)))
    cuts += [gland(cyl(d, 6 * SHEET, x, GLAND_DEPTH - depth, -3 * SHEET)) for x, depth, d in floor_holes]
    return b.cut(cuts).removeSplitter()


def back_plugs():
    """Afsluitplugjes in de vier gaten in de rug: bolle kop buiten, klikrand binnen."""
    out = []
    for x, y in corners(BACK_HOLE):
        head = cyl(BACK_PLUG_D, BACK_PLUG_H, x, y, -BACK_PLUG_H)
        head = head.makeFillet(2.0, [e for e in head.Edges if e.BoundBox.ZMax < -BACK_PLUG_H + 1e-6])
        out.append(head.fuse([cyl(BACK_HOLE_D, SHEET, x, y, 0), cyl(BACK_HOLE_D + 1.5, 2, x, y, SHEET)]).removeSplitter())
    return Part.makeCompound(out)


def mounting_plate():
    p = box(PLATE, PLATE, PLATE_T, PLATE_BACK)
    c = (PLATE - PLATE_NOTCH) / 2
    cuts = [box(PLATE_NOTCH + 0.01, PLATE_NOTCH + 0.01, 3 * PLATE_T, PLATE_BACK - PLATE_T, x, y) for x, y in corners(c)]
    cuts += [cyl(9, 3 * PLATE_T, x, y, PLATE_BACK - PLATE_T) for x, y in corners(PLATE_STUD)]
    cuts += [cyl(PLATE_HOLE_D, 3 * PLATE_T, x, y, PLATE_BACK - PLATE_T)
             for x, y in corners(PLATE_STUD, PLATE_HOLE) + corners(PLATE_HOLE, PLATE_STUD)]
    return p.cut(cuts)


def plate_studs():
    out = []
    for x, y in corners(PLATE_STUD):
        s = cyl(14, PLATE_BACK - SHEET, x, y, SHEET).fuse([cyl(8, PLATE_T + 12, x, y, PLATE_BACK),
                                                          hexagon(13, 6.5, x, y, PLATE_FRONT)])
        out.append(s.removeSplitter())
    return Part.makeCompound(out)


def gland_part(length, width, t, z, opening):
    p = rounded(length, width, t, GLAND_R, z)
    cuts = [cyl(GLAND_HOLE_D, 3 * t, x, y, z - t) for x, y in GLAND_HOLES]
    if opening:
        cuts.append(box(GLAND_OPEN_L, GLAND_OPEN_W, 3 * t, z - t))
    return gland(p.cut(cuts))


def gland_screws():
    """M5 van onderen door de plaat, moer binnen op de verdiepte rand."""
    out = []
    for x, y in GLAND_HOLES:
        s = cyl(5, SHEET + GLAND_RECESS + 6, x, y, -SHEET).fuse([hexagon(8, 3.5, x, y, -SHEET - 3.5),
                                                                hexagon(8, 4, x, y, GLAND_RECESS)])
        out.append(gland(s.removeSplitter()))
    return Part.makeCompound(out)


def ground_screw_body():
    a, x0 = V(1, 0, 0), -WIDTH / 2 + SHEET
    return Part.makeCylinder(3, 16, V(x0, -215, 90), a).fuse(
        Part.makeCylinder(6, 4, V(x0 + 6, -215, 90), a)).removeSplitter()


def door_shell():
    z0 = BODY_D + DOOR_GAP
    d = rounded(WIDTH, HEIGHT, DOOR_DEPTH, CORNER_R, z0)
    d = d.cut(rounded(WIDTH - 2 * SHEET, HEIGHT - 2 * SHEET, DOOR_DEPTH, CORNER_R - SHEET, z0 - SHEET))
    cuts = [hinge_axis_cyl(HINGE_D + 1, HINGE_L + 2, sy * HINGE_Y) for sy in (-1, 1)]
    cuts += [cyl(20, 4 * SHEET, LOCK_X, sy * LOCK_Y, FRONT_IN - SHEET) for sy in (-1, 1)]
    return d.cut(cuts)


def door_gasket():
    z = BODY_D + LIP
    r = HALF_OPEN - SHEET / 2
    return rounded(2 * r + 14, 2 * r + 14, FRONT_IN - z, 8, z).cut(
        rounded(2 * r - 14, 2 * r - 14, 30, 4, z - 10))


def lock(sy):
    """Kwartslag-slot, gesloten getekend: de tong grijpt achter de omgezette rand."""
    y = sy * LOCK_Y
    cam_t = 3.0
    cam_z = BODY_D - SHEET - 0.5 - cam_t
    s = cyl(28, 3, LOCK_X, y, DEPTH).fuse([
        cyl(20, 14, LOCK_X, y, DEPTH - 14),
        hexagon(26, 5, LOCK_X, y, FRONT_IN - 5),
        cyl(9, DEPTH - 14 - cam_z + 5, LOCK_X, y, cam_z - 5),
        box(CAM_L + 8, 15, cam_t, cam_z, LOCK_X + CAM_L / 2 - 4, y)])
    # driehoekig sleutelgat
    pts = [V(LOCK_X, y, DEPTH - 6) + FreeCAD.Rotation(V(0, 0, 1), 90 + 120 * i).multVec(V(6, 0, 0)) for i in range(4)]
    return s.cut(cyl(16, 10, LOCK_X, y, DEPTH - 6).cut(
        Part.Face(Part.makePolygon(pts)).extrude(V(0, 0, 8)))).removeSplitter()


def to_robot_axes(shape):
    m = FreeCAD.Placement(V(0, 0, HEIGHT / 2), FreeCAD.Rotation(V(1, 0, 0), 90)).toMatrix()
    return shape.transformed(m, True)


def make_parts(floor_holes=()):
    """Alle onderdelen in robot-assen, deur dicht. floor_holes: zelf te boren gaten in de bodem,
    lijst van (x vanaf het hart, afstand tot de rug, diameter)."""
    plug = [cyl(9, 1.5, WIDTH / 2 - FLANGE / 2, sy * HINGE_Y, BODY_D) for sy in (-1, 1)]
    hinges = Part.makeCompound([hinge_axis_cyl(HINGE_D, HINGE_L, sy * HINGE_Y) for sy in (-1, 1)])
    body = {
        "body_shell": (body_shell(floor_holes), "ral7035"),
        "mounting_plate": (mounting_plate(), "zinc"),
        "mounting_plate_studs": (plate_studs(), "steel"),
        "gland_gasket": (gland_part(GLAND_L, GLAND_W, GLAND_GASKET, GLAND_T - SHEET, True), "rubber"),
        "gland_plate": (gland_part(GLAND_L, GLAND_W, GLAND_T, -SHEET, False), "ral7035"),
        "gland_screws": (gland_screws(), "steel"),
        "ground_screw_body": (ground_screw_body(), "steel"),
        "hinges": (hinges, "steel"),
        "back_plugs": (back_plugs(), "steel"),
        "plugs": (Part.makeCompound(plug), "white"),
    }
    door = {
        "door_shell": (door_shell(), "ral7035"),
        "door_gasket": (door_gasket(), "rubber"),
        "lock_top": (lock(1), "steel"),
        "lock_bottom": (lock(-1), "steel"),
        "ground_screw_door": (cyl(6, 16, -240, -235, FRONT_IN - 16).fuse(
            cyl(12, 4, -240, -235, FRONT_IN - 10)).removeSplitter(), "steel"),
    }
    return {g: {n: (to_robot_axes(s), c) for n, (s, c) in items.items()} for g, items in
            (("body", body), ("door", door))}


def door_placement(angle):
    """Placement van de deur; 0 = dicht, positief = open (scharnier links, gezien vanaf de voorkant)."""
    axis = V(HINGE_AXIS[0], -HINGE_AXIS[1], 0)
    return FreeCAD.Placement(V(0, 0, 0), FreeCAD.Rotation(V(0, 0, 1), -angle), axis)


def check(parts):
    flat = {n: s for items in parts.values() for n, (s, _) in items.items()}
    names = list(flat)
    for n in names:
        assert flat[n].isValid(), n
    # deur dicht: niets overlapt; deur open: niets van de deur raakt de kast
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            v = flat[a].common(flat[b]).Volume
            assert v < 0.5, f"{a} en {b} overlappen {v:.1f} mm3"
    for angle in (3, 10, 30, 60, 90, 120):
        for n, (s, _) in parts["door"].items():
            if n.startswith("lock"):   # tong staat dan niet meer achter de rand
                continue
            t = s.copy()
            t.Placement = door_placement(angle).multiply(t.Placement)
            for m, (o, _) in parts["body"].items():
                v = t.common(o).Volume
                assert v < 0.5, f"deur {angle} graden: {n} raakt {m}, {v:.1f} mm3"


def build():
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")   # kleuren vragen de FreeCAD GUI, zonder venster
    import FreeCADGui
    import MeshPart
    here = Path(__file__).resolve().parent
    name = "vevor_ip_kast_60x60x20"
    parts = make_parts()
    check(parts)

    FreeCADGui.showMainWindow()
    import ImportGui
    doc = FreeCAD.newDocument(name)
    root = doc.addObject("App::Part", "vevor_ip_kast")
    for group, items in parts.items():
        part = doc.addObject("App::Part", "cabinet" if group == "body" else "door")
        root.addObject(part)
        for label, (shape, color) in items.items():
            obj = doc.addObject("Part::Feature", label)
            obj.Shape = shape
            obj.ViewObject.ShapeColor = COLORS[color]
            part.addObject(obj)
    doc.recompute()
    doc.saveAs(str(here / f"{name}.FCStd"))
    ImportGui.export([root], str(here / f"{name}.step"))
    shapes = {n: s for items in parts.values() for n, (s, _) in items.items()}
    mesh = MeshPart.meshFromShape(Shape=Part.makeCompound(list(shapes.values())), LinearDeflection=0.1,
                                  AngularDeflection=0.3)
    mesh.write(str(here / f"{name}.stl"))
    steel = sum(s.Volume for n, s in shapes.items() if "gasket" not in n and "plugs" not in n) * 7.85e-6
    for n in ("body_shell", "door_shell", "mounting_plate"):
        b = shapes[n].BoundBox
        print(n, [round(v, 2) for v in (b.XMin, b.XMax, b.YMin, b.YMax, b.ZMin, b.ZMax)], len(shapes[n].Solids))
    print("staal kg", round(steel, 2), "| mesh facetten", mesh.CountFacets)
    print("rug -> achterkant montageplaat", PLATE_BACK, "| plaat -> deur", FRONT_IN - PLATE_FRONT)


if __name__ == "__main__":
    build()
