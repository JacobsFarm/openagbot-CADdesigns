import importlib.util
import os
import sys

import FreeCAD as App
import Part
from FreeCAD import Vector as V

import agbot_params as P
import agbot_parts as G

DOC_NAME = "Ekko_OpenAgbot"
FOLDER = os.path.dirname(os.path.abspath(__file__))
SAVE_PATH = os.path.join(FOLDER, "Ekko_OpenAgbot.FCStd")
CABINET_SCRIPT = os.path.join(FOLDER, "..", "..", "smart-panel", "panel", "parts", "VEVOR IP kast 60x60x20",
                              "make_vevor_ip_kast.py")

COLOR = {
    "tire": (0.07, 0.07, 0.07),
    "rim": (0.14, 0.14, 0.15),
    "hub": (0.32, 0.33, 0.35),
    "axle": (0.78, 0.79, 0.81),
    "fork": (0.46, 0.47, 0.50),
    "top_plate": (0.50, 0.38, 0.30),
    "zinc": (0.82, 0.84, 0.87),
    "beam_lower": (0.47, 0.31, 0.22),
    "beam_upper": (0.11, 0.11, 0.12),
    "bearing": (0.10, 0.27, 0.62),
    "stepper": (0.06, 0.06, 0.07),
    "aluminium": (0.80, 0.82, 0.84),
    "spider": (1.00, 0.42, 0.05),
    "wood": (0.74, 0.54, 0.31),
    "white": (0.96, 0.96, 0.95),
    "base_plate": (0.62, 0.63, 0.66),
    "wall": (0.95, 0.55, 0.10),
    "cover": (0.15, 0.62, 0.25),
}

UNITS = {
    "RL": (-1, -1, False),
    "RR": (1, -1, False),
    "FL": (-1, 1, True),
    "FR": (1, 1, True),
}


def new_part(doc, parent, name, label, pos=(0.0, 0.0, 0.0), rot_z=0.0):
    part = doc.addObject("App::Part", name)
    part.Label = label
    part.Placement = App.Placement(V(*pos), App.Rotation(V(0, 0, 1), rot_z))
    if parent is not None:
        parent.addObject(part)
    return part


SMOOTH = ("tire", "rim", "hub", "white")


def add_shape(doc, parent, name, label, shape, color, pos=None, visible=True, smooth=False):
    if isinstance(shape, (list, tuple)):
        shape = Part.makeCompound(list(shape))
    obj = doc.addObject("Part::Feature", name)
    obj.Label = label
    obj.Shape = shape
    if pos is not None:
        obj.Placement = App.Placement(V(*pos), App.Rotation()).multiply(obj.Placement)
    parent.addObject(obj)
    view = obj.ViewObject
    if view is not None:
        view.ShapeColor = color
        view.Visibility = visible
        if smooth:
            view.DisplayMode = "Shaded"
    return obj


def make_shapes():
    lower_housing, lower_ring = G.flange_bearing(up=False)
    upper_housing, upper_ring = G.flange_bearing(up=True)
    coupling_hubs, coupling_spider = G.coupling()
    return {
        "tire": G.tire(),
        "rim": G.rim(),
        "hub_motor": G.hub_motor(),
        "bushes": G.axle_bushes(),
        "cable": G.motor_cable(),
        "axle": G.axle(),
        "wheel_hardware": G.wheel_hardware(),
        "top_plate": G.top_plate(),
        "side_plate": {-1: G.side_plate(-1), 1: G.side_plate(1)},
        "axle_bracket": {-1: G.axle_bracket(-1), 1: G.axle_bracket(1)},
        "spacer_block": G.spacer_block(),
        "frame_bolts": G.frame_bolts_rear(),
        "beam_bolts": G.beam_bolts(),
        "feet_plate": G.plate_feet_stepper_motor(),
        "feet_hardware": G.feet_hardware(),
        "kingpin": G.stepper_motor_axle(),
        "coupling": coupling_hubs,
        "coupling_spider": coupling_spider,
        "gearbox_shaft": G.gearbox_shaft(),
        "upper_plate": G.plate_stepper_motor(P.z_upper_plate_bot),
        "lower_plate": G.plate_stepper_motor(P.z_lower_plate_bot),
        "lower_bearing": lower_housing,
        "lower_bearing_ring": lower_ring,
        "upper_bearing": upper_housing,
        "upper_bearing_ring": upper_ring,
        "stepper_plate": G.plate_stepper_motor(P.z_stepper_plate_bot),
        "stepper_gearbox": G.stepper_gearbox(),
        "stepper_motor": G.stepper_motor(),
        "steering_hardware": G.steering_hardware(),
        "induction_plate": G.induction_sensor_plate(),
        "induction": G.induction_sensor(),
    }


def build_wheel_unit(doc, parent, tag, shapes, steer_deg):
    sx, sy, front = UNITS[tag]
    x = sx * P.align_width / 2.0
    y = sy * P.align_length / 2.0
    side = "left" if sx < 0 else "right"
    where = "front" if front else "rear"
    unit = new_part(doc, parent, tag + "_unit", "wheel_unit_%s_%s" % (where, side), pos=(x, y, P.ground_to_axle))
    moving = unit
    if front:
        moving = new_part(doc, unit, tag + "_steered", "steered_part_%s_%s" % (where, side), rot_z=steer_deg)

    def add(target, key, label, shape, color):
        return add_shape(doc, target, "%s_%s" % (tag, key), "%s_%s" % (label, tag), shape, COLOR[color],
                         smooth=color in SMOOTH)

    add(moving, "tire", "tire", shapes["tire"], "tire")
    add(moving, "rim", "rim", shapes["rim"], "rim")
    add(moving, "hub", "hub_motor", shapes["hub_motor"], "hub")
    add(moving, "axle", "axle", shapes["axle"], "axle")
    add(moving, "bushes", "axle_spacer_bushes", shapes["bushes"], "zinc")
    add(moving, "cable", "motor_cable", shapes["cable"], "stepper")
    add(moving, "top_plate", "bracket_top_plate", shapes["top_plate"], "top_plate")
    add(moving, "side_l", "bracket_side_plate_left", shapes["side_plate"][-1], "fork")
    add(moving, "side_r", "bracket_side_plate_right", shapes["side_plate"][1], "fork")
    add(moving, "axle_br_l", "axle_bracket_left", shapes["axle_bracket"][-1], "fork")
    add(moving, "axle_br_r", "axle_bracket_right", shapes["axle_bracket"][1], "fork")
    hardware = list(shapes["wheel_hardware"])
    if front:
        hardware += shapes["feet_hardware"]
    add(moving, "wheel_hw", "wheel_hardware", hardware, "zinc")

    if front:
        add(moving, "feet_plate", "plate_feet_stepper_motor", shapes["feet_plate"], "fork")
        add(moving, "shaft", "stepper_motor_axle", shapes["kingpin"], "axle")
        add(moving, "coupling", "jaw_coupling_hubs", shapes["coupling"], "aluminium")
        add(moving, "coupling_spider", "jaw_coupling_spider", shapes["coupling_spider"], "spider")
        add(moving, "gearbox_shaft", "gearbox_shaft", shapes["gearbox_shaft"], "axle")
        add(unit, "upper_plate", "bearing_plate_upper", shapes["upper_plate"], "fork")
        add(unit, "lower_plate", "bearing_plate_lower", shapes["lower_plate"], "fork")
        add(unit, "lower_bearing", "flange_bearing_lower", shapes["lower_bearing"], "bearing")
        add(unit, "lower_ring", "flange_bearing_lower_ring", shapes["lower_bearing_ring"], "axle")
        add(unit, "upper_bearing", "flange_bearing_upper", shapes["upper_bearing"], "bearing")
        add(unit, "upper_ring", "flange_bearing_upper_ring", shapes["upper_bearing_ring"], "axle")
        add(unit, "stepper_plate", "plate_stepper_motor", shapes["stepper_plate"], "zinc")
        add(unit, "gearbox", "stepper_gearbox_5to1", shapes["stepper_gearbox"], "stepper")
        add(unit, "motor", "stepper_motor_nema34", shapes["stepper_motor"], "stepper")
        add(unit, "steer_hw", "steering_hardware", shapes["steering_hardware"], "zinc")
        add(unit, "induction_plate", "induction_sensor_plate", shapes["induction_plate"], "fork")
        body, head, nuts, cable = shapes["induction"]
        add(unit, "induction_body", "induction_sensor_LJ8A3", body, "aluminium")
        add(unit, "induction_head", "induction_sensor_head", head, "spider")
        add(unit, "induction_nuts", "induction_sensor_nuts", nuts, "zinc")
        add(unit, "induction_cable", "induction_sensor_cable", cable, "stepper")
    else:
        add(unit, "spacer", "wooden_spacer_block", shapes["spacer_block"], "wood")
        add(unit, "frame_bolts", "frame_bolts", shapes["frame_bolts"], "zinc")
    add(unit, "beam_bolts", "beam_bolts", shapes["beam_bolts"], "zinc")
    return unit


def build_antennas(doc, parent):
    """Twee antennes op de linker uiteinden van de voorste en achterste dwarsbalk: achter = master (GPS1), voor = slave (GPS2)."""
    dome, base, rest = G.gnss_antenna()
    adapter = G.gnss_adapter()
    hardware = G.gnss_hardware()
    spacer = G.gnss_spacer()
    z = P.ground_to_axle + P.z_lower_beam_top + P.gnss_spacer
    for tag, s, label in (("rear", -1, "rear_master_GPS1"), ("front", 1, "front_slave_GPS2")):
        group = new_part(doc, parent, "Antenna_" + tag, "gnss_antenna_" + label, pos=(P.gnss_x, s * P.gnss_y, z))
        for name, shape, color in (("dome", dome, "white"), ("base", base, "hub"), ("insert", rest, "aluminium"),
                                   ("bolt_5_8_11UNC_welded_M10x140", adapter, "zinc"),
                                   ("washer_nut_M10", hardware, "zinc"),
                                   ("spacer_tube_40x40", spacer, "beam_lower")):
            obj = add_shape(doc, group, "gnss_%s_%s" % (name, tag), "gnss_%s_%s" % (name, tag), shape, COLOR[color],
                            smooth=color == "white")
            if name in ("dome", "base", "insert"):   # TNC-connector (+x) langs de balk naar het midden draaien
                obj.Placement = App.Placement(V(0, 0, 0), App.Rotation(V(0, 0, 1), -s * 90.0)).multiply(obj.Placement)


def build_chassis(doc, parent):
    chassis = new_part(doc, parent, "Chassis", "chassis_frame")
    z_lower = P.ground_to_axle + P.z_lower_beam_bot + P.beam_profile / 2.0
    z_upper = P.ground_to_axle + P.z_upper_beam_bot + P.beam_profile / 2.0

    beam_1 = G.chassis_beam_1()
    beam_2 = G.chassis_beam_2()

    names_y = [("front_outer", 1, 1), ("front_inner", 1, -1), ("rear_inner", -1, 1), ("rear_outer", -1, -1)]
    for label, s_c, s_o in names_y:
        y = s_c * P.align_length / 2.0 + s_o * P.bracket_top_hole_dist_y / 2.0
        add_shape(doc, chassis, "lower_beam_" + label, "chassis_beam_1_" + label, beam_1, COLOR["beam_lower"],
                  pos=(0.0, y, z_lower))
    names_x = [("left_outer", -1, -1), ("left_inner", -1, 1), ("right_inner", 1, -1), ("right_outer", 1, 1)]
    for label, s_c, s_o in names_x:
        x = s_c * P.align_width / 2.0 + s_o * P.upper_beam_offset_x
        add_shape(doc, chassis, "upper_beam_" + label, "chassis_beam_2_" + label, beam_2, COLOR["beam_upper"],
                  pos=(x, 0.0, z_upper))

    build_antennas(doc, chassis)
    return chassis


def load_cabinet():
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location("make_vevor_ip_kast", os.path.normpath(CABINET_SCRIPT))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def build_cabinets(doc, parent):
    """Links en rechts een schakelkast op twee pootjes, deur naar buiten, in de lengte midden op de robot."""
    K = load_cabinet()
    # gaten in de kastbodem: hart van de sleuven in de pootjes, kast met het hart van de bak boven de pootjes
    mid = K.BODY_D / 2.0
    holes = [(s * P.cabinet_leg_pos_y + y, mid + sx * P.cabinet_leg_top_slot_x / 2.0, P.m10_bolt_diameter)
             for s in (-1, 1) for sx in (-1, 1) for y in G.cabinet_leg_top_bolts(s)]
    parts = K.make_parts(holes)
    leg = G.cabinet_leg()
    z = P.ground_to_axle + P.z_upper_beam_top
    for tag, side, label in (("L", -1, "left"), ("R", 1, "right")):
        group = new_part(doc, parent, "Cabinet_" + tag, "cabinet_" + label, pos=(side * P.align_width / 2.0, 0.0, z))
        for s, where in ((1, "front"), (-1, "rear")):
            pos = (0.0, s * P.cabinet_leg_pos_y, 0.0)
            name = "cabinet_leg_%s_%s" % (label, where)
            add_shape(doc, group, name, name, leg, COLOR["zinc"], pos=pos)
            add_shape(doc, group, name + "_hw", name + "_hardware", G.cabinet_leg_hardware(s, K.SHEET), COLOR["axle"],
                      pos=pos)
        # voorkant van de kast (-y) naar buiten draaien
        box_part = new_part(doc, group, "Vevor_" + tag, "vevor_ip_kast_" + label,
                            pos=(-side * mid, 0.0, P.cabinet_leg_height), rot_z=side * 90.0)
        door = new_part(doc, box_part, "Vevor_door_" + tag, "vevor_door_" + label)
        for key, target in (("body", box_part), ("door", door)):
            for name, (shape, color) in parts[key].items():
                add_shape(doc, target, "vevor_%s_%s" % (name, tag), "%s_%s" % (name, label), shape, K.COLORS[color])


def set_cabinet_doors(left_deg, right_deg, doc=None):
    """Kastdeuren openen, 0 = dicht."""
    doc = doc or App.getDocument(DOC_NAME)
    K = load_cabinet()
    for name, angle in (("Vevor_door_L", left_deg), ("Vevor_door_R", right_deg)):
        doc.getObject(name).Placement = K.door_placement(angle)
    doc.recompute()


def build_optional_frame(doc, parent):
    group = new_part(doc, parent, "Optional_frame_cover", "optional_frame_cover_NOT_ON_PHOTOS")
    x = P.align_width / 2.0
    z_plate = P.ground_to_axle + P.z_upper_beam_top + P.connect_plate_thick / 2.0
    wall_x = x - (P.bracket_total_width / 2.0 - P.connect_plate_thick / 2.0) - P.connect_plate_thick / 2.0
    add_shape(doc, group, "main_base_plate", "main_base_plate", G.main_base_plate(), COLOR["base_plate"],
              pos=(x, 0.0, z_plate), visible=False)
    add_shape(doc, group, "upright_wall", "upright_wall", G.upright_wall(), COLOR["wall"],
              pos=(wall_x, 0.0, z_plate), visible=False)
    add_shape(doc, group, "protection_cover", "protection_cover", G.protection_cover(), COLOR["cover"],
              pos=(x, 0.0, z_plate), visible=False)
    return group


def set_steering(left_deg, right_deg, doc=None):
    doc = doc or App.getDocument(DOC_NAME)
    for name, angle in (("FL_steered", left_deg), ("FR_steered", right_deg)):
        doc.getObject(name).Placement = App.Placement(V(0, 0, 0), App.Rotation(V(0, 0, 1), angle))
    doc.recompute()


def build(save_path=SAVE_PATH, steer_left=None, steer_right=None, with_optional_frame=False):
    steer = {
        "FL": P.steer_left_deg if steer_left is None else steer_left,
        "FR": P.steer_right_deg if steer_right is None else steer_right,
    }
    if DOC_NAME in App.listDocuments():
        App.closeDocument(DOC_NAME)
    doc = App.newDocument(DOC_NAME)
    doc.Label = "Ekko OpenAgbot"
    doc.Comment = ("Gegenereerd met freecad/build_agbot.py uit freecad/agbot_params.py. "
                   "x = rechts, y = rijrichting (voor = +y), z = omhoog, grond = z 0. "
                   "Stuurhoek: Placement-rotatie van steered_part_front_left/right.")
    robot = new_part(doc, None, "Robot", "Ekko_OpenAgbot_robot")

    shapes = make_shapes()
    build_chassis(doc, robot)
    for tag in ("RL", "RR", "FL", "FR"):
        build_wheel_unit(doc, robot, tag, shapes, steer.get(tag, 0.0))
    build_cabinets(doc, robot)
    if with_optional_frame:
        build_optional_frame(doc, robot)

    doc.recompute()
    if save_path:
        doc.saveAs(save_path)
    return doc
