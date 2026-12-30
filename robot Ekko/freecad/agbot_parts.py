import math
import os

import FreeCAD as App
import Part
from FreeCAD import Vector as V

import agbot_params as P

X = V(1, 0, 0)
Y = V(0, 1, 0)
Z = V(0, 0, 1)


# ---------------------------------------------------------------------
# Basisfuncties
# ---------------------------------------------------------------------
def box(sx, sy, sz, cx=0.0, cy=0.0, cz=0.0):
    return Part.makeBox(sx, sy, sz, V(cx - sx / 2.0, cy - sy / 2.0, cz - sz / 2.0))


def cyl(d, h, axis="z", cx=0.0, cy=0.0, cz=0.0):
    r = d / 2.0
    if axis == "x":
        return Part.makeCylinder(r, h, V(cx - h / 2.0, cy, cz), X)
    if axis == "y":
        return Part.makeCylinder(r, h, V(cx, cy - h / 2.0, cz), Y)
    return Part.makeCylinder(r, h, V(cx, cy, cz - h / 2.0), Z)


def moved(shape, x=0.0, y=0.0, z=0.0):
    s = shape.copy()
    s.translate(V(x, y, z))
    return s


def rotated(shape, angle, axis=Z, base=V(0, 0, 0)):
    s = shape.copy()
    s.rotate(base, axis, angle)
    return s


def fuse_all(shapes):
    shapes = list(shapes)
    result = shapes[0]
    if len(shapes) > 1:
        result = result.fuse(shapes[1:])
    try:
        result = result.removeSplitter()
    except Exception:
        pass
    return result


def vertical_edges(shape):
    edges = []
    for e in shape.Edges:
        a = e.Vertexes[0].Point
        b = e.Vertexes[-1].Point
        if abs(a.x - b.x) < 1e-6 and abs(a.y - b.y) < 1e-6 and abs(a.z - b.z) > 1e-6:
            edges.append(e)
    return edges


def profile_face(start, segments, plane="xy"):
    def pt(u, v):
        return V(u, v, 0) if plane == "xy" else V(u, 0, v)

    edges = []
    cur = pt(*start)
    for seg in segments:
        if seg[0] == "L":
            end = pt(*seg[1])
            edges.append(Part.LineSegment(cur, end).toShape())
        else:
            mid = pt(*seg[1])
            end = pt(*seg[2])
            edges.append(Part.Arc(cur, mid, end).toShape())
        cur = end
    return Part.Face(Part.Wire(edges))


def revolve_x(face):
    return face.revolve(V(0, 0, 0), X, 360)


def revolve_z(face):
    return face.revolve(V(0, 0, 0), Z, 360)


def hex_prism(af, h, z0=0.0, cx=0.0, cy=0.0):
    r = af / math.sqrt(3.0)
    pts = [V(cx + r * math.cos(math.radians(60 * i)), cy + r * math.sin(math.radians(60 * i)), z0) for i in range(6)]
    pts.append(pts[0])
    return Part.Face(Part.makePolygon(pts)).extrude(V(0, 0, h))


def nut(af, m, d):
    return hex_prism(af, m).cut(cyl(d, m + 2.0, "z", cz=m / 2.0))


def washer(od, t, d):
    return Part.makeCylinder(od / 2.0, t).cut(cyl(d, t + 2.0, "z", cz=t / 2.0))


def bolt(d, af, k, length):
    # kop z -k..0, schacht z 0..length
    return hex_prism(af, k, z0=-k).fuse(Part.makeCylinder(d / 2.0, length))


def bolt_up(d, af, k, length):
    # kop z 0..k, schacht z -length..0
    return hex_prism(af, k).fuse(Part.makeCylinder(d / 2.0, length, V(0, 0, -length)))


def along_x(shape, x0, side, y=0.0, z=0.0):
    s = rotated(shape, 90.0 * side, Y)
    s.translate(V(side * x0, y, z))
    return s


def hole_positions(min_value, max_value):
    out = []
    v = min_value
    while v <= max_value + 1e-6:
        out.extend([v, -v])
        v += P.grid_step
    return out


# ---------------------------------------------------------------------
# Wiel en hubmotor (lokaal: oorsprong = hart as, x = aslijn, z omhoog)
# ---------------------------------------------------------------------
def _ring(x0, x1, r_in, r_out):
    return Part.makeCylinder(r_out, x1 - x0, V(x0, 0, 0), X).cut(Part.makeCylinder(r_in, x1 - x0, V(x0, 0, 0), X))


def tire():
    """200/70R16 Galaxy Garden Pro R-3+: schuine noppen naar de schouder en een rij blokken op de rand."""
    w = P.tire_width / 2.0
    lug_h = P.tire_lug_height
    ro = P.tire_dia / 2.0 - lug_h
    rr = P.rim_dia / 2.0
    wb = P.rim_width / 2.0
    rf = P.rim_flange_dia / 2.0
    sr = 30.0   # schouderradius
    c = math.cos(math.radians(45.0))
    seg = [
        ("L", (w - sr, ro)),
        ("A", ((w - sr) + sr * c, (ro - sr) + sr * c), (w, ro - sr)),
        ("L", (w, rr + 62.0)),
        ("A", (wb + 14.0, rf + 8.0), (wb, rf)),   # zijwand komt boven de velgrand uit
        ("L", (wb, rr)),
        ("L", (-wb, rr)),
        ("L", (-wb, rf)),
        ("A", (-(wb + 14.0), rf + 8.0), (-w, rr + 62.0)),
        ("L", (-w, ro - sr)),
        ("A", (-((w - sr) + sr * c), (ro - sr) + sr * c), (-(w - sr), ro)),
    ]
    core = revolve_x(profile_face((-(w - sr), ro), seg))
    if lug_h <= 0:
        return core
    top = P.tire_dia / 2.0
    # omhullende van het profiel: houdt de noppen binnen de bandmaat en laat de schouder rond lopen
    env = revolve_x(profile_face((-w, rr + 100.0), [
        ("L", (-w, top - sr - 6.0)), ("A", (-(w - 9.0), top - 9.0), (-(w - sr - 6.0), top)),
        ("L", (w - sr - 6.0, top)), ("A", (w - 9.0, top - 9.0), (w, top - sr - 6.0)),
        ("L", (w, rr + 100.0)), ("L", (-w, rr + 100.0))]))
    depth = 75.0
    z_mid = top + 2.0 - depth / 2.0
    pitch = 360.0 / P.tire_lug_count
    group = []
    for side in (-1, 1):
        bar = rotated(box(82.0, 24.0, depth), -side * 38.0, Z)   # V-punt wijst bovenop de band naar voren (+y)
        bar.translate(V(side * 35.0, 0, z_mid))
        block = box(27.0, 32.0, depth, side * 86.0, 26.0, z_mid)
        for part in (bar, block):
            part = part.common(env).cut(Part.makeCylinder(ro - 3.0, 2.0 * w + 10.0, V(-w - 5.0, 0, 0), X))
            group.append((part, 0.0 if side > 0 else pitch / 2.0))
    lugs = []
    for i in range(P.tire_lug_count):
        for part, offset in group:
            lugs.append(rotated(part, i * pitch + offset, X))
    return core.fuse(lugs)


def rim():
    """Stalen velg: randen, velgzitting en een verdiept middendeel rond het motorhuis."""
    h = P.rim_width / 2.0
    f = h + P.rim_wall * 2.0
    rf = P.rim_flange_dia / 2.0
    rr = P.rim_dia / 2.0
    ri = P.hub_dia / 2.0
    seg = [
        ("L", (-h, rf)), ("L", (-h, rr)), ("L", (-h + 25.0, rr)), ("L", (-h + 40.0, rr - 9.0)),
        ("L", (h - 40.0, rr - 9.0)), ("L", (h - 25.0, rr)), ("L", (h, rr)), ("L", (h, rf)), ("L", (f, rf)),
        ("L", (f, rr - P.rim_wall)), ("L", (h - 10.0, ri)), ("L", (-h + 10.0, ri)),
        ("L", (-f, rr - P.rim_wall)), ("L", (-f, rf)),
    ]
    return revolve_x(profile_face((-f, rf), seg))


def _flange_cross():
    """Kruisflens met 4 M10 gaten aan de kabelkant (+x)."""
    x0 = P.hub_cover_width / 2.0
    t = P.hub_flange_height
    hy, hz = P.hub_flange_holes[0] / 2.0, P.hub_flange_holes[1] / 2.0
    xm = x0 + t / 2.0
    length = math.hypot(hy, hz)
    angle = math.degrees(math.atan2(hz, hy))
    parts = [cyl(84.0, t, "x", xm)]
    for a in (angle, 180.0 - angle, 180.0 + angle, -angle):
        parts.append(rotated(box(t, length, 30.0, xm, length / 2.0, 0), a, X))
    parts += [cyl(32.0, t, "x", xm, sy * hy, sz * hz) for sy in (-1, 1) for sz in (-1, 1)]
    tools = [cyl(P.m10_bolt_diameter, t + 2, "x", xm, sy * hy, sz * hz) for sy in (-1, 1) for sz in (-1, 1)]
    tools.append(cyl(52.0, t + 2, "x", xm))
    return fuse_all(parts).cut(tools)


def hub_motor():
    """Motorhuis met twee zijdeksels, dekselbouten en kruisflens."""
    half = P.hub_cover_width / 2.0
    rb = P.bolt_dia / 2.0
    body = _ring(-half, half, rb, P.hub_cover_dia / 2.0)
    web = _ring(-30.0, 30.0, P.hub_cover_dia / 2.0 - 1.0, P.hub_dia / 2.0)
    boss = [_ring(-half - 8.0, -half, rb, 40.0), _ring(half, half + 8.0, rb, 24.0)]
    screws = []
    for side in (-1, 1):
        for i in range(P.hub_screw_count):
            a = math.radians(360.0 * i / P.hub_screw_count)
            screws.append(cyl(P.hub_screw_dia, 4.0, "x", side * (half + 2.0),
                              P.hub_screw_pcd / 2.0 * math.cos(a), P.hub_screw_pcd / 2.0 * math.sin(a)))
    return fuse_all([body, web, _flange_cross()] + boss + screws)


def axle():
    """As M24 met twee platte kanten; in het midden het ronde deel door het motorhuis."""
    length = P.axle_length
    flats = cyl(P.axle_round_dia, length, "x").common(box(length + 2.0, P.axle_flat_width, P.axle_round_dia + 2.0))
    return flats.fuse(cyl(P.axle_round_dia, P.hub_cover_width, "x"))


def axle_bushes():
    """Vulbussen tussen het motorhuis en de zijplaten van de vork."""
    half = P.hub_width / 2.0
    start = P.hub_cover_width / 2.0 + 8.0
    ro = P.hub_shoulder_dia / 2.0
    return [_ring(start, half, P.bolt_dia / 2.0, ro), _ring(-half, -start, P.bolt_dia / 2.0, ro)]


def motor_cable():
    """Kabel uit het einde van de holle as (kabelkant, +x), alleen het eerste stuk."""
    x = P.axle_length / 2.0
    path = Part.makePolygon([V(x, 0, 0), V(x + 14.0, 0, -6.0), V(x + 14.0, 0, -110.0)])
    wire = Part.Wire(path.Edges)
    profile = Part.Wire(Part.makeCircle(5.0, wire.Vertexes[0].Point, wire.Edges[0].tangentAt(0)))
    return wire.makePipeShell([profile], True, True, 1)


def wheel_hardware():
    items = []
    x_out = P.inner_width / 2.0 + P.bracket_thick + P.axle_bracket_thickness
    axle_nut = nut(P.axle_nut_af, P.axle_nut_thick, P.bolt_dia)
    axle_washer = washer(P.axle_washer_dia, P.axle_washer_thick, P.bolt_dia)
    nut10 = nut(P.m10_head_af, P.m10_nut_m, P.rod_dia)
    bolt10 = bolt(P.rod_dia, P.m10_head_af, P.m10_head_k,
                  P.bracket_thick + P.axle_bracket_thickness + P.m10_nut_m + P.rear_bolt_nut_clearance)
    for side in (-1, 1):
        items.append(along_x(axle_washer, x_out, side))
        items.append(along_x(axle_nut, x_out + P.axle_washer_thick, side))
        for sy in (-1, 1):
            y = sy * P.axle_hole_distance
            items.append(along_x(bolt10, P.inner_width / 2.0, side, y))
            items.append(along_x(nut10, x_out, side, y))
    return items


# ---------------------------------------------------------------------
# Wielbeugel (zelfde geometrie als bracket_top_plate / bracket_side_plate / axle_bracket)
# ---------------------------------------------------------------------
def top_plate():
    t = P.bracket_thick
    zc = P.arm_height + t / 2.0
    plate = box(P.bracket_total_width, P.side_plate_top_width, t, 0, 0, zc)
    tools = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            tools.append(cyl(P.bracket_bolt_diameter, t + 10, "z",
                             sx * P.bracket_top_hole_dist_x / 2.0, sy * P.bracket_top_hole_dist_y / 2.0, zc))
            tools.append(cyl(P.bracket_m8_bolt_diameter, t + 10, "z",
                             sx * P.bracket_top_hole_distance_centrum_holes / 2.0,
                             sy * P.bracket_top_hole_distance_centrum_holes / 2.0, zc))
            tools.append(box(t + P.laser_tolerance, P.tab_length + P.laser_tolerance, t + 10,
                             sx * (P.inner_width / 2.0 + t / 2.0), sy * P.tab_offset_y, zc))
    return plate.cut(tools)


def side_plate(side):
    t = P.bracket_thick
    h_total = P.arm_height + P.axle_bottom_dist
    zc = (P.arm_height - P.axle_bottom_dist) / 2.0
    yw = P.side_plate_width - 2 * P.extra_space_bracket
    xc = -(P.inner_width / 2.0 + t / 2.0)
    parts = [box(t, yw, h_total, xc, 0, zc)]
    for sy in (-1, 1):
        parts.append(box(P.extra_space_bracket, t, h_total, xc - P.extra_space_bracket / 2.0, sy * yw / 2.0, zc))
        parts.append(box(t, P.tab_length, t, xc, sy * P.tab_offset_y, P.arm_height + t / 2.0))
    plate = fuse_all(parts)
    tools = [
        # sleuf tot de bovenkant van het ronde deel van de as
        box(t + 10, P.axle_dia, P.axle_bottom_dist + P.bolt_dia / 2.0, xc, 0, (P.bolt_dia / 2.0 - P.axle_bottom_dist) / 2.0),
        cyl(P.axle_hole_diameter, t + 10, "x", xc, P.axle_hole_distance, 0),
        cyl(P.axle_hole_diameter, t + 10, "x", xc, -P.axle_hole_distance, 0),
    ]
    z = -P.axle_bottom_dist + P.side_hole_start_from_bottom
    z_end = P.arm_height - P.side_hole_start_from_bottom
    while z <= z_end + 1e-6:
        for sy in (-1, 1):
            tools.append(cyl(P.bracket_bolt_diameter, t + 20, "y", xc - P.extra_space_bracket / 2.0, sy * yw / 2.0, z))
        z += P.side_hole_pitch
    plate = plate.cut(tools)
    if side > 0:
        plate = rotated(plate, 180.0)
    return plate


def axle_bracket(side):
    t = P.axle_bracket_thickness
    x0 = P.inner_width / 2.0 + P.bracket_thick
    hw = P.axle_hex_width / 2.0
    hs = P.axle_hex_straight_part / 2.0
    hh = P.axle_hex_height / 2.0
    pts = [(hw, hs), (hw, -hs), (0, -hh), (-hw, -hs), (-hw, hs), (0, hh)]
    wire = Part.makePolygon([V(x0, y, z) for (y, z) in pts] + [V(x0, pts[0][0], pts[0][1])])
    solid = Part.Face(wire).extrude(V(t, 0, 0))
    xm = x0 + t / 2.0
    d_hole = cyl(P.axle_round_dia, t + 2, "x", xm).common(box(t + 2, P.axle_flat_width, P.axle_round_dia + 2, xm))
    holes = [cyl(P.axle_hole_diameter, t + 2, "x", xm, sy * P.axle_hole_distance, 0) for sy in (-1, 1)]
    solid = solid.cut([d_hole] + holes)
    if side < 0:
        solid = rotated(solid, 180.0)
    return solid


# ---------------------------------------------------------------------
# Frame: kokerbalken en achterste afstandsblok
# ---------------------------------------------------------------------
def tube_beam(length, positions, extra_holes=()):
    p = P.beam_profile
    t = P.beam_thickness
    tube = box(length, p, p).cut(box(length + 1.0, p - 2 * t, p - 2 * t))
    tools = [cyl(P.bracket_bolt_diameter, p + 10, "z", cx=x) for x in positions]
    tools += [cyl(d, p + 10, "z", cx=x) for (x, d) in extra_holes]
    return tube.cut(tools)


def chassis_beam_1(extra_holes=()):
    lo = P.chassis_width_min / 2.0 - P.bracket_top_hole_dist_x / 2.0
    return tube_beam(P.beam_length_1, hole_positions(lo, P.beam_1_hole_max_x), extra_holes)


def chassis_beam_2():
    lo = P.chassis_length_min / 2.0 - P.bracket_top_hole_dist_y / 2.0
    hi = P.chassis_length_max / 2.0 + P.bracket_top_hole_dist_y / 2.0
    cabinet = [s * y for y in P.cabinet_holes_y for s in (-1, 1)]   # pootjes van de schakelkast
    return rotated(tube_beam(P.beam_length_2, cabinet + hole_positions(lo, hi)), 90.0)


def spacer_block():
    h = P.steering_gap
    zc = P.z_top_plate_top + h / 2.0
    block = box(P.spacer_block_width, P.spacer_block_length, h, 0, 0, zc)
    tools = [cyl(P.bracket_bolt_diameter, h + 2, "z", sx * P.bracket_top_hole_dist_x / 2.0,
                 sy * P.bracket_top_hole_dist_y / 2.0, zc) for sx in (-1, 1) for sy in (-1, 1)]
    return block.cut(tools)


def frame_bolts_rear():
    items = []
    z_nut = P.z_top_plate_bot - P.m10_nut_m
    length = P.z_lower_beam_top - (z_nut - P.rear_bolt_nut_clearance)
    bolt10 = bolt_up(P.rod_dia, P.m10_head_af, P.m10_head_k, length)
    nut10 = nut(P.m10_head_af, P.m10_nut_m, P.rod_dia)
    for sx in (-1, 1):
        for sy in (-1, 1):
            x = sx * P.bracket_top_hole_dist_x / 2.0
            y = sy * P.bracket_top_hole_dist_y / 2.0
            items.append(moved(bolt10, x, y, P.z_lower_beam_top))
            items.append(moved(nut10, x, y, z_nut))
    return items


def beam_bolts():
    # bovenste balk op onderste balk, vier kruispunten per wielunit
    items = []
    z_nut = P.z_lower_beam_bot - P.m10_nut_m
    length = P.z_upper_beam_top - (z_nut - P.rear_bolt_nut_clearance)
    bolt10 = bolt_up(P.rod_dia, P.m10_head_af, P.m10_head_k, length)
    nut10 = nut(P.m10_head_af, P.m10_nut_m, P.rod_dia)
    for sx in (-1, 1):
        for sy in (-1, 1):
            x = sx * P.upper_beam_offset_x
            y = sy * P.bracket_top_hole_dist_y / 2.0
            items.append(moved(bolt10, x, y, P.z_upper_beam_top))
            items.append(moved(nut10, x, y, z_nut))
    return items


# ---------------------------------------------------------------------
# Stuurconstructie voorwielen
# ---------------------------------------------------------------------
def plate_feet_stepper_motor():
    t = P.stepper_feet_thick
    zc = P.z_top_plate_top + t / 2.0
    pitch = P.bracket_top_hole_distance_centrum_holes / 2.0
    tools = [cyl(P.stepper_axle_spigot_dia + P.stepper_feet_axle_clearance, t + 2, "z", cz=zc)]
    tools += [cyl(P.m8_bolt_diameter, t + 2, "z", sx * pitch, sy * pitch, zc) for sx in (-1, 1) for sy in (-1, 1)]
    return box(P.stepper_feet_size, P.stepper_feet_size, t, 0, 0, zc).cut(tools)


def feet_hardware():
    items = []
    pitch = P.bracket_top_hole_distance_centrum_holes / 2.0
    length = P.stepper_feet_thick + P.bracket_thick + P.m8_nut_m + P.rear_bolt_nut_clearance
    bolt8 = bolt_up(8.0, P.m8_head_af, P.m8_head_k, length)
    nut8 = nut(P.m8_head_af, P.m8_nut_m, 8.0)
    for sx in (-1, 1):
        for sy in (-1, 1):
            items.append(moved(bolt8, sx * pitch, sy * pitch, P.z_feet_top))
            items.append(moved(nut8, sx * pitch, sy * pitch, P.z_top_plate_bot - P.m8_nut_m))
    return items


def stepper_motor_axle():
    r_spigot = P.stepper_axle_spigot_dia / 2.0
    c = P.stepper_axle_spigot_chamfer
    z_seat = P.stepper_axle_spigot_length
    z_stub = z_seat + P.stepper_axle_length
    axle = fuse_all([
        Part.makeCone(r_spigot - c, r_spigot, c),
        Part.makeCylinder(r_spigot, z_seat - c, V(0, 0, c)),
        Part.makeCylinder(P.stepper_axle_dia / 2.0, P.stepper_axle_length, V(0, 0, z_seat)),
        Part.makeCylinder(P.stepper_axle_stub_dia / 2.0, P.stepper_axle_stub_length, V(0, 0, z_stub)),
    ])
    # gefreesde spiebaan met ronde uiteinden, aan de +x kant
    w = P.stepper_axle_key_width
    x0 = P.stepper_axle_stub_dia / 2.0 - P.stepper_axle_key_depth
    zc = z_stub + P.stepper_axle_stub_length / 2.0
    dz = (P.stepper_axle_key_length - w) / 2.0
    slot = [Part.makeBox(20.0, w, 2.0 * dz, V(x0, -w / 2.0, zc - dz))]
    slot += [Part.makeCylinder(w / 2.0, 20.0, V(x0, 0, zc + s * dz), X) for s in (-1, 1)]
    return moved(axle.cut(slot), z=P.z_top_plate_top)


def flange_bearing(up):
    """UCFL207, up=True ligt op de bovenste lagerplaat, up=False hangt onder de onderste."""
    f = P.bearing_flange_thick
    h = P.bearing_housing_height
    half = P.bearing_bolt_pitch / 2.0
    r_mid = P.bearing_width / 2.0
    r_ear = P.bearing_ear_dia / 2.0
    # omhullende van het huis en de twee oren
    sin_a = (r_mid - r_ear) / half
    cos_a = math.sqrt(1.0 - sin_a ** 2)
    pts = [V(half + r_ear * sin_a, r_ear * cos_a, 0), V(r_mid * sin_a, r_mid * cos_a, 0),
           V(-r_mid * sin_a, r_mid * cos_a, 0), V(-half - r_ear * sin_a, r_ear * cos_a, 0),
           V(-half - r_ear * sin_a, -r_ear * cos_a, 0), V(-r_mid * sin_a, -r_mid * cos_a, 0),
           V(r_mid * sin_a, -r_mid * cos_a, 0), V(half + r_ear * sin_a, -r_ear * cos_a, 0)]
    web = Part.Face(Part.makePolygon(pts + [pts[0]])).extrude(V(0, 0, f))
    ears = [Part.makeCylinder(r_ear, f, V(s * half, 0, 0)) for s in (-1, 1)]
    housing = fuse_all([Part.makeCylinder(r_mid, h), web] + ears)
    tools = [cyl(P.bearing_race_dia, 2.0 * h + 2, "z")]
    tools += [cyl(P.bearing_bolt_hole, f + 2, "z", s * half, 0, f / 2.0) for s in (-1, 1)]
    housing = housing.cut(tools)
    ring_len = P.bearing_total_height - P.bearing_ring_start
    ring = Part.makeCylinder(P.bearing_ring_dia / 2.0, ring_len, V(0, 0, P.bearing_ring_start)).fuse(
        Part.makeCylinder(P.bearing_race_dia / 2.0, P.bearing_race_len, V(0, 0, P.bearing_race_start)))
    ring = ring.cut(cyl(P.stepper_axle_dia, 4.0 * h, "z"))
    out = []
    for part in (housing, ring):
        if not up:
            part = rotated(part, 180.0, X)
        part = rotated(part, P.steer_plate_extra_hole_angle + 90.0)
        out.append(moved(part, z=P.z_upper_plate_top if up else P.z_lower_plate_bot))
    return out


def plate_stepper_motor(z_bot):
    t = P.steer_plate_thick
    zc = t / 2.0
    w = P.steer_plate_slot_width
    r_in = P.steer_plate_slot_r_in
    r_out = P.steer_plate_slot_r_out
    plate = box(P.steer_plate_length, P.steer_plate_width, t, 0, 0, zc)
    tools = [cyl(P.steer_plate_center_hole, t + 2, "z", cz=zc)]
    for sx in (-1, 1):
        for sy in (-1, 1):
            tools.append(cyl(P.bracket_bolt_diameter, t + 2, "z", sx * P.bracket_top_hole_dist_y / 2.0,
                             sy * P.bracket_top_hole_dist_x / 2.0, zc))
    slot = fuse_all([
        box(r_out - r_in, w, t + 2, (r_in + r_out) / 2.0, 0, zc),
        cyl(w, t + 2, "z", r_in, 0, zc),
        cyl(w, t + 2, "z", r_out, 0, zc),
    ])
    for a in (45.0, 135.0, 225.0, 315.0):
        tools.append(rotated(slot, a))
    for a in (P.steer_plate_extra_hole_angle, P.steer_plate_extra_hole_angle + 180.0):
        r = P.steer_plate_extra_hole_r
        tools.append(cyl(P.m16_bolt_diameter, t + 2, "z", r * math.cos(math.radians(a)),
                         r * math.sin(math.radians(a)), zc))
    return moved(rotated(plate.cut(tools), 90.0), z=z_bot)


def _coupling_legs(width, height):
    legs = [rotated(Part.makeBox(P.coupling_dia, width, height, V(0, -width / 2.0, -height / 2.0)), 60.0 * i)
            for i in range(6)]
    return legs[0].fuse(legs[1:])


def coupling():
    """Klauwkoppeling: (naven, rubberen ster). Zonder klemsleuven en schroeven."""
    d = P.coupling_dia
    gap = P.coupling_len - 2.0 * P.coupling_hub_len
    axial = P.coupling_axial_gap
    zc = P.z_coupling_bot + P.coupling_len / 2.0

    def hub(bore, up):
        body = Part.makeCylinder(d / 2.0, P.coupling_hub_len, V(0, 0, gap / 2.0))
        ring = Part.makeCylinder(d / 2.0, gap - axial, V(0, 0, -gap / 2.0 + axial)).cut(
            cyl(P.coupling_jaw_inner_dia, 2.0 * gap, "z"))
        jaws = ring.cut(_coupling_legs(P.coupling_leg_width, 2.0 * gap)).Solids
        # klauwen op 30, 150 en 270 graden; na omkeren van de andere naaf vullen die de overige plaatsen
        mine = [j for j in jaws if round(math.degrees(math.atan2(j.CenterOfMass.y, j.CenterOfMass.x)) % 360 - 30) % 120 == 0]
        body = fuse_all([body] + mine)
        key = Part.makeBox(bore / 2.0 + P.coupling_key_depth, P.stepper_axle_key_width, P.coupling_len,
                           V(0, -P.stepper_axle_key_width / 2.0, 0))
        body = body.cut([cyl(bore, 2.0 * P.coupling_len, "z"), key])
        return body if up else rotated(body, 180.0, X)

    h = gap - 2.0 * axial
    spider = cyl(P.coupling_jaw_inner_dia - 0.2, h).fuse(_coupling_legs(P.coupling_leg_width - 0.1, h))
    spider = spider.common(cyl(P.coupling_spider_dia, h)).cut(cyl(P.coupling_spider_hole, h + 2.0))
    hubs = [hub(P.gearbox_shaft_dia, True), hub(P.stepper_axle_stub_dia, False)]
    return [moved(part, z=zc) for part in hubs], moved(spider, z=zc)


def gearbox_shaft():
    return Part.makeCylinder(P.gearbox_shaft_dia / 2.0, P.gearbox_shaft_len,
                             V(0, 0, P.z_stepper_plate_top - P.gearbox_shaft_len))


def stepper_gearbox():
    g = P.gearbox_size
    f = P.gearbox_flange_thick
    m = P.gearbox_motor_flange
    lower = box(g, g, f, 0, 0, f / 2.0)
    lower = lower.makeFillet(5.0, vertical_edges(lower))
    upper = box(g, g, m, 0, 0, P.gearbox_len - m / 2.0)
    upper = upper.makeFillet(5.0, vertical_edges(upper))
    body = Part.makeCylinder(P.gearbox_body_dia / 2.0, P.gearbox_len - f - m, V(0, 0, f))
    pilot = Part.makeCylinder(P.gearbox_pilot_dia / 2.0, P.gearbox_pilot_len, V(0, 0, -P.gearbox_pilot_len))
    tools = [cyl(P.gearbox_shaft_dia, 2.0 * P.gearbox_pilot_len + 10.0, "z")]
    hole = P.gearbox_hole_dist / 2.0
    tools += [cyl(P.m6_bolt_diameter, f + 2.0, "z", sx * hole, sy * hole, f / 2.0) for sx in (-1, 1) for sy in (-1, 1)]
    return moved(fuse_all([lower, body, upper, pilot]).cut(tools), z=P.z_stepper_plate_top)


def stepper_motor():
    m = P.motor_size
    body = box(m, m, P.motor_len, 0, 0, P.motor_len / 2.0)
    body = body.makeChamfer(P.stepper_chamfer, vertical_edges(body))
    return moved(body, z=P.z_gearbox_top)


def steering_hardware():
    items = []
    # M10 draadstangen door beide lagerplaten, de onderste balken en de motorplaat
    nut10 = nut(P.m10_head_af, P.m10_nut_m, P.rod_dia)
    z_bot = P.z_lower_plate_bot - P.m10_nut_m - P.rod_below_nut
    z_top = P.z_stepper_plate_top + P.m10_nut_m + P.rod_above_nut
    rod = Part.makeCylinder(P.rod_dia / 2.0, z_top - z_bot, V(0, 0, z_bot))
    # M6 bouten van de planeetkast
    f6 = P.gearbox_flange_thick
    bolt6 = bolt_up(6.0, P.m6_head_af, P.m6_head_k, f6 + P.steer_plate_thick + P.m6_nut_m + P.rear_bolt_nut_clearance)
    nut6 = nut(P.m6_head_af, P.m6_nut_m, 6.0)
    hole = P.gearbox_hole_dist / 2.0
    for sx in (-1, 1):
        for sy in (-1, 1):
            x = sx * P.bracket_top_hole_dist_x / 2.0
            y = sy * P.bracket_top_hole_dist_y / 2.0
            items.append(moved(rod, x, y))
            # op de voorste twee draadeinden ligt de sensorbeugel onder de moer
            z_clamp = P.z_upper_plate_top + (P.induction_plate_thick if sy > 0 else 0)
            for z in (P.z_lower_plate_bot - P.m10_nut_m, z_clamp, P.z_stepper_plate_bot - P.m10_nut_m,
                      P.z_stepper_plate_top):
                items.append(moved(nut10, x, y, z))
            items.append(moved(bolt6, sx * hole, sy * hole, P.z_stepper_plate_top + f6))
            items.append(moved(nut6, sx * hole, sy * hole, P.z_stepper_plate_bot - P.m6_nut_m))
    # M14 bouten van de lagers, koppen aan de lagerkant, moeren tussen de onderste balken
    f = P.bearing_flange_thick
    length = f + P.steer_plate_thick + P.m14_nut_m + P.rear_bolt_nut_clearance
    bolt14 = bolt_up(14.0, P.m14_head_af, P.m14_head_k, length)
    nut14 = nut(P.m14_head_af, P.m14_nut_m, 14.0)
    for a in (P.steer_plate_extra_hole_angle + 90.0, P.steer_plate_extra_hole_angle + 270.0):
        x = P.bearing_bolt_pitch / 2.0 * math.cos(math.radians(a))
        y = P.bearing_bolt_pitch / 2.0 * math.sin(math.radians(a))
        items.append(moved(bolt14, x, y, P.z_upper_plate_top + f))
        items.append(moved(nut14, x, y, P.z_upper_plate_bot - P.m14_nut_m))
        items.append(moved(rotated(bolt14, 180.0, X), x, y, P.z_lower_plate_bot - f))
        items.append(moved(nut14, x, y, P.z_lower_plate_top))
    return items


# ---------------------------------------------------------------------
# Inductiesensor op een Z-beugel (oorsprong = as van de wielunit, z als de stuurkop)
# ---------------------------------------------------------------------
def induction_sensor_plate():
    """Zoals parts/induction_sensor_plate.scad (stalen versie)."""
    t = P.induction_plate_thick
    z0 = P.z_upper_plate_top
    y_edge = P.induction_plate_edge
    y_in = y_edge - P.induction_top_depth
    y_out = P.induction_hole_y + P.induction_d / 2 + P.induction_hole_edge
    x_left = P.induction_hole_x - P.induction_left_edge
    width = P.induction_right_edge - x_left
    drop = P.induction_drop

    def block(x, y, z, dx, dy, dz):
        return Part.makeBox(dx, dy, dz, V(x, y, z0 + z))

    plate = fuse_all([
        block(x_left, y_in, 0, width, y_edge + t - y_in, t),
        block(x_left, y_edge, -drop, width, t, drop + t),
        block(x_left, y_edge, -drop, width, y_out - y_edge, t),
    ])
    rod_y = P.bracket_top_hole_dist_y / 2.0
    w = P.induction_slot_w
    tools = []
    for sx in (-1, 1):
        x = sx * P.bracket_top_hole_dist_x / 2.0
        tools.append(_slot(w, rod_y - (y_in - w), t + 2, "y", x, (rod_y + y_in - w) / 2.0, z0 + t / 2.0))
    # uitsparing linksboven, met afgeronde binnenhoek
    r = P.induction_notch_r
    xn = -P.induction_notch_edge
    y0, ly = y_in - 1, y_edge + t - y_in + 2
    tools += [block(xn - 200, y0, -t + r, 200, ly, 200), block(xn - 200, y0, -t, 200 - r, ly, 200),
              Part.makeCylinder(r, ly, V(xn - r, y0, z0 - t + r), Y)]
    tools.append(cyl(P.induction_hole_dia, t + 2, "z", P.induction_hole_x, P.induction_hole_y, z0 - drop + t / 2.0))
    return plate.cut(tools)


def induction_sensor():
    """Geeft (huls, kop, moeren, kabel). Draad als gladde cilinder."""
    d = P.induction_d
    z_face = P.z_top_plate_top + P.induction_gap
    z_leg = P.z_upper_plate_top - P.induction_drop
    at = V(P.induction_hole_x, P.induction_hole_y, 0)

    def pipe(dia, z, h):
        return Part.makeCylinder(dia / 2.0, h, at + V(0, 0, z))

    head = pipe(d - 1.5, z_face, 2.0)
    body = pipe(d, z_face + 2.0, P.induction_len - 2.0)
    n = nut(P.induction_nut_af, P.induction_nut_m, d)
    nuts = [moved(n, at.x, at.y, z_leg - P.induction_nut_m), moved(n, at.x, at.y, z_leg + P.induction_plate_thick)]
    cable = pipe(4.0, z_face + P.induction_len, 20.0)
    return body, head, nuts, cable


# ---------------------------------------------------------------------
# Pootje van de schakelkast (oorsprong = midden, z 0 = bovenkant van de balken)
# ---------------------------------------------------------------------
def _slot(width, travel, h, axis, x, y, z):
    ends = [(x + s * travel / 2.0, y) if axis == "x" else (x, y + s * travel / 2.0) for s in (-1, 1)]
    size = (travel, width) if axis == "x" else (width, travel)
    return fuse_all([box(size[0], size[1], h, x, y, z)] + [cyl(width, h, "z", ex, ey, z) for ex, ey in ends])


def cabinet_leg_foot_rows():
    n = P.cabinet_leg_foot_slots
    return [(i - (n - 1) / 2.0) * P.cabinet_leg_foot_pitch for i in range(n)]


def cabinet_leg():
    t = P.cabinet_leg_thick
    r = P.cabinet_leg_bend_radius
    h = P.cabinet_leg_height
    x_up = P.cabinet_leg_top_width / 2.0   # buitenkant staander
    x_end = x_up + P.cabinet_leg_foot_length
    c = math.cos(math.radians(45.0))

    def arc(cx, cz, rad, sx, sz, end):
        return "A", (cx + sx * rad * c, cz + sz * rad * c), end

    right = [
        ("L", (x_end, 0)), ("L", (x_end, t)), ("L", (x_up + r, t)),
        arc(x_up + r, t + r, r, -1, -1, (x_up, t + r)),
        ("L", (x_up, h - t - r)),
        arc(x_up - t - r, h - t - r, r + t, 1, 1, (x_up - t - r, h)),
        ("L", (0, h)), ("L", (0, h - t)), ("L", (x_up - t - r, h - t)),
        arc(x_up - t - r, h - t - r, r, 1, 1, (x_up - t, h - t - r)),
        ("L", (x_up - t, t + r)),
        arc(x_up + r, t + r, r + t, -1, -1, (x_up + r, 0)),
    ]
    half = profile_face((x_up + r, 0), right, plane="xz").extrude(V(0, P.cabinet_leg_width, 0))
    half = moved(half, y=-P.cabinet_leg_width / 2.0)
    leg = fuse_all([half, rotated(half, 180.0)])
    d = P.m10_bolt_diameter
    tools = [_slot(d, P.cabinet_leg_foot_travel, 3 * t, "x", s * P.upper_beam_offset_x, y, t / 2.0)
             for s in (-1, 1) for y in cabinet_leg_foot_rows()]
    tools += [_slot(d, P.cabinet_leg_top_travel, 3 * t, "y", sx * P.cabinet_leg_top_slot_x / 2.0, 0.0,
                    h - t / 2.0) for sx in (-1, 1)]
    # honingraat in de staanders voor tie-rips
    pitch = P.cabinet_leg_hex_size + P.cabinet_leg_hex_web
    rad = P.cabinet_leg_hex_size / math.sqrt(3.0)
    for r in range(P.cabinet_leg_hex_rows):
        n = P.cabinet_leg_hex_cols
        z = h / 2.0 + (r - (P.cabinet_leg_hex_rows - 1) / 2.0) * pitch * math.sin(math.radians(60.0))
        for i in range(n):
            y = (i - (n - 1) / 2.0 + (r % 2 - 0.5) / 2.0) * pitch   # rijen om en om een halve steek
            pts = [V(x_up - 2.0 * t, y + rad * math.sin(math.radians(a)), z + rad * math.cos(math.radians(a)))
                   for a in range(0, 361, 60)]
            hex_tool = Part.Face(Part.makePolygon(pts)).extrude(V(3.0 * t, 0, 0))
            tools += [hex_tool, moved(hex_tool, x=-(2.0 * x_up - t))]
    return leg.cut(tools)


def cabinet_leg_top_bolts(side_y):
    """Bouten door de kastbodem, naast de losse bodemplaat van de kast."""
    return [-side_y * offset for offset in P.cabinet_leg_top_bolts]


def cabinet_leg_hardware(side_y, floor_thick):
    """Bouten door de twee bestaande balkgaten (side_y = -1 of 1: kant van de buitenste rij) en door de kastbodem."""
    items = []
    t = P.cabinet_leg_thick
    od, tw = 20.0, 2.0   # sluitring M10
    ring = washer(od, tw, P.rod_dia)
    nut10 = nut(P.m10_head_af, P.m10_nut_m, P.rod_dia)
    beam_bolt = bolt_up(P.rod_dia, P.m10_head_af, P.m10_head_k,
                        tw + t + P.beam_profile + P.m10_nut_m + P.rear_bolt_nut_clearance)
    for sx in (-1, 1):
        for y in (-side_y * P.grid_step / 4.0, side_y * P.grid_step * 3.0 / 4.0):   # balkgat 275 en 325
            x = sx * P.upper_beam_offset_x
            items += [moved(ring, x, y, t), moved(beam_bolt, x, y, t + tw), moved(nut10, x, y, -P.beam_profile - P.m10_nut_m)]
    h = P.cabinet_leg_height
    top_bolt = bolt_up(P.rod_dia, P.m10_head_af, P.m10_head_k,
                       2 * tw + floor_thick + t + P.m10_nut_m + P.rear_bolt_nut_clearance)
    for sx in (-1, 1):
        for y in cabinet_leg_top_bolts(side_y):
            x = sx * P.cabinet_leg_top_slot_x / 2.0
            items += [moved(ring, x, y, h + floor_thick), moved(top_bolt, x, y, h + floor_thick + tw),
                      moved(ring, x, y, h - t - tw), moved(nut10, x, y, h - t - tw - P.m10_nut_m)]
    return items


# ---------------------------------------------------------------------
# GNSS antenne (oorsprong = bovenkant van de balk waarop hij staat, z = omhoog)
# ---------------------------------------------------------------------
def gnss_antenna():
    """Fabrikantmodel, gedraaid naar z omhoog, onderkant op de kop van de 5/8 bout. Geeft (kap, voet, rest)."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "robot Bruut", "openscad", "imports",
                        P.gnss_antenna_step)
    if not os.path.isfile(path):
        raise IOError("Antennemodel ontbreekt: %s\nDownload: %s" % (os.path.normpath(path), P.gnss_antenna_url))
    z = P.m10_head_k + P.unc58_head_k - P.gnss_antenna_bottom
    solids = [moved(rotated(s, 90.0, X), z=z) for s in Part.read(path).Solids]
    by_volume = sorted(solids, key=lambda s: -s.Volume)
    dome = max(by_volume[:2], key=lambda s: s.BoundBox.ZMax)
    base = [s for s in by_volume[:2] if not s.isSame(dome)]
    return dome, base[0], by_volume[2:]


def gnss_adapter():
    """5/8"-11 bout en M10 x 100 bout kop op kop gelast. Draad als gladde cilinder."""
    k10, k58 = P.m10_head_k, P.unc58_head_k
    m10 = hex_prism(P.m10_head_af, k10).fuse(Part.makeCylinder(P.rod_dia / 2.0, P.gnss_bolt_length,
                                                               V(0, 0, -P.gnss_bolt_length)))
    unc = hex_prism(P.unc58_head_af, k58, z0=k10).fuse(
        Part.makeCylinder(P.unc58_dia / 2.0, P.unc58_length, V(0, 0, k10 + k58)))
    r = P.m10_head_af / 2.0
    weld = revolve_z(profile_face((r - 0.5, k10), [("L", (r + 2.5, k10)), ("L", (r - 0.5, k10 - 3.0)),
                                                   ("L", (r - 0.5, k10))], plane="xz"))
    return fuse_all([m10, unc, weld])


def gnss_spacer():
    """Stukje koker 40x40x2 (zoals Bruut) tussen de dwarsbalk en de adapter; 60 breed zou de bovenbalk raken."""
    h, w, t = P.gnss_spacer, 40.0, 2.0
    tube = box(w, w, h, 0, 0, -h / 2.0).cut(box(w - 2 * t, w + 1, h - 2 * t, 0, 0, -h / 2.0))
    return tube.cut(cyl(P.bracket_bolt_diameter, h + 2, "z", cz=-h / 2.0))


def gnss_hardware():
    """Sluitring en moer M10 onder de dwarsbalk (oorsprong = bovenkant afstandskoker)."""
    z = -P.gnss_spacer - P.beam_profile - P.gnss_washer_thick
    ring = washer(P.gnss_washer_dia, P.gnss_washer_thick, P.rod_dia)
    n = nut(P.m10_head_af, P.m10_nut_m, P.rod_dia)
    return [moved(ring, z=z), moved(n, z=z - P.m10_nut_m)]


# ---------------------------------------------------------------------
# Optioneel frame met afdekkap (chassis_frame_asm.scad), niet op de foto's
# ---------------------------------------------------------------------
def main_base_plate():
    t = P.connect_plate_thick
    plate = box(P.bracket_total_width, P.base_plate_length, t)
    lo = P.base_length_min / 2.0 - P.bracket_top_hole_dist_y / 2.0
    hi = P.base_length_max / 2.0 + P.bracket_top_hole_dist_y / 2.0
    tools = []
    y = lo
    while y <= hi + 1e-6:
        for bx in (-1, 1):
            for sy in (-1, 1):
                tools.append(cyl(P.bolt_dia, t + 10, "z", bx * P.bracket_top_hole_dist_x / 2.0, sy * y))
        y += P.grid_step
    return plate.cut(tools)


def upright_wall():
    t = P.connect_plate_thick
    length = P.base_plate_length
    height = P.upright_height
    wall = box(t, length, height, t / 2.0, 0, height / 2.0)
    pts = [(0, 0), (P.bracket_total_width, 0), (P.top_side_width, height), (0, height)]
    parts = [wall]
    for sy in (-1, 1):
        y_in = sy * length / 2.0
        wire = Part.makePolygon([V(u, y_in, v) for (u, v) in pts] + [V(pts[0][0], y_in, pts[0][1])])
        flap = Part.Face(wire).extrude(V(0, -sy * t, 0))
        hole = cyl(20.0, t + 2.0, "y", P.hole_distance_cover, y_in - sy * t / 2.0, height - 30.0)
        parts.append(flap.cut(hole))
    return fuse_all(parts)


def protection_cover():
    t = P.cover_thick
    eff_b = P.bracket_total_width + 2 * P.cover_clearance
    eff_l = P.base_plate_length + 2 * P.cover_clearance
    z_start = P.connect_plate_thick / 2.0 - P.cover_overlap
    h_wand = P.cover_total_height - z_start
    x_out = P.bracket_total_width / 2.0 + P.cover_clearance + t / 2.0
    parts = [
        box(eff_b + t, eff_l + 2 * t, t, 0, 0, h_wand + t / 2.0),
        box(t, eff_l + 2 * t, h_wand, x_out, 0, h_wand / 2.0),
    ]
    pts = [
        (x_out, 0),
        (x_out, h_wand),
        (-(P.bracket_total_width / 2.0 + P.cover_clearance + 3.0), h_wand),
        (-(P.top_side_width / 2.0 + P.cover_clearance), 0),
    ]
    for sy in (-1, 1):
        y_c = sy * (eff_l / 2.0 + t / 2.0)
        wire = Part.makePolygon([V(u, y_c - t / 2.0, v) for (u, v) in pts] + [V(pts[0][0], y_c - t / 2.0, pts[0][1])])
        parts.append(Part.Face(wire).extrude(V(0, t, 0)))
    return moved(fuse_all(parts), z=z_start)
