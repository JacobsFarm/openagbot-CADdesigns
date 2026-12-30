import math

# =====================================================================
# Bruut OpenAgbot - FreeCAD parameters
# Spiegel van config/parameters.scad (zelfde namen, zelfde waarden).
# Onderaan staan de nieuwe parameters voor de stuurconstructie (voorwielen).
# Assen: x = rechts, y = rijrichting (voor = +y), z = omhoog, grond = z 0.
# =====================================================================

# Global Chassis Dimensions
chassis_width = 1050   # kies een veelvoud van 50
chassis_length = 1000   # kies een veelvoud van 50

# Modulair gatenpatroon
grid_step = 50   # universele stapgrootte voor alle gaten

# bolt diameters
m16_bolt_diameter = 17.0
m12_bolt_diameter = 12.4
m10_bolt_diameter = 10.4
m8_bolt_diameter = 8.4
m6_bolt_diameter = 6.4

# Bereiken voor de robot afmetingen
chassis_width_min = 350
chassis_width_max = 1050
chassis_length_min = 700
chassis_length_max = 1100
base_length_min = 800
base_length_max = 1300

# Beam profile (gekocht)
beam_profile = 40
beam_thickness = 2
beam_length_1 = 1500   # onderste balken (dwars, x-richting)
beam_length_2 = 1300   # bovenste balken (lengte, y-richting)
upper_beam_offset_x = 150   # hart wiel -> hart bovenste balk (stuurkop zit ertussen)
beam_1_hole_max_x = chassis_width_max / 2 + upper_beam_offset_x + grid_step   # buitenste gat onderste balk

# Upright & cover
base_plate_length = 1300
connect_plate_thick = 5
upright_height = 500
top_side_width = 60
cover_thick = 5
cover_clearance = 10
cover_overlap = 10
cover_total_height = 530
hole_distance_cover = 30

# Motor & wheel data (Quinder hubmotor met 4.00-8 tractorband)
tire_dia = 430
tire_width = 100
hub_dia = 160
hub_width = 140   # Quinder: vorkbreedte 138 mm
axle_dia = 10.2   # sleufbreedte / platte kant van de as
bolt_dia = 14.2   # ronde deel van de as

# Bracket geometry
bracket_thick = 4
bracket_bolt_diameter = 10.4
bracket_m8_bolt_diameter = 8.4
tire_clearance = 130
side_plate_top_width = 240
side_plate_width = 240

# Side plate
axle_bottom_dist = 35
extra_space_bracket = 40
side_hole_start_from_bottom = 20
side_hole_pitch = 100
tab_length = 40
tab_offset_y = 40
laser_tolerance = 1.0

# Top plate
bracket_top_hole_dist_x = 100
bracket_top_hole_dist_y = 150
bracket_top_hole_distance_centrum_holes = 50

arm_height = (tire_dia / 2) + tire_clearance
inner_width = hub_width
bracket_total_width = inner_width + (extra_space_bracket * 2) + (2 * bracket_thick)
bracket_top_z = arm_height + bracket_thick

# Axle bracket
axle_hex_width = 110
axle_hex_height = 40
axle_hex_straight_part = 30
axle_bracket_thickness = 4
axle_hole_diameter = 10.3
axle_hole_distance = 40
axle_flat_width = axle_dia
axle_round_dia = bolt_dia


# =====================================================================
# Nieuw voor FreeCAD: wiel, hubmotor en bevestigingsmiddelen
# =====================================================================
ground_to_axle = tire_dia / 2   # as-hoogte boven de grond
rim_dia = 8 * 25.4   # 8 inch velg
tire_bead_width = 86   # breedte van de band op de velg
tire_lug_height = 14   # tractorprofiel binnen tire_dia (0 = gladde band)
tire_lug_count = 22   # noppen per helft
tire_lug_width = 14
tire_lug_length = 50
tire_lug_angle = 40   # graden t.o.v. de aslijn (chevron)
tire_lug_center = 26   # axiale positie van het hart van de noppen
hub_cover_dia = 150   # motorhuis zijdeksel
hub_shoulder_dia = 32   # asschouder tegen de vorkplaat
hub_shoulder_len = 8
axle_length = 186
axle_nut_af = 22   # M14
axle_nut_thick = 11
axle_washer_dia = 28
axle_washer_thick = 2.5

m10_head_af = 17
m10_head_k = 6.4
m10_nut_m = 8.4
m8_head_af = 13
m8_head_k = 5.3
m8_nut_m = 6.8
m6_head_af = 10
m6_head_k = 4
m6_nut_m = 5
m14_head_af = 22
m14_head_k = 8.8
m14_nut_m = 12.8
rod_dia = 10

rear_bolt_nut_clearance = 3   # draaduiteinde onder de moer


# =====================================================================
# Stuurconstructie voorwielen
# Onderdelen uit de OpenSCAD bestanden en STEP modellen, de opbouw volgens de foto's
# =====================================================================
steering_gap = 55   # bovenkant top plate -> onderkant onderste balken; achter gevuld door houten blok
steer_left_deg = 0.0   # stuurhoek linkervoorwiel (+ = naar links)
steer_right_deg = 0.0   # stuurhoek rechtervoorwiel

# plate_stepper_motor: 190 x 160 x 5, 150 x 100 gatenpatroon. Drie per wiel: motorplaat, lagerplaat op en lagerplaat onder de onderste balken
steer_plate_length = bracket_top_hole_dist_y + beam_profile   # 190, langs y
steer_plate_width = 160   # langs x
steer_plate_thick = 5
steer_plate_center_hole = 73.5   # gat voor de centreerrand van 73 mm (PX86 / NEMA34)
steer_plate_slot_width = 7.0   # NEMA34 sleuven op de diagonalen
steer_plate_slot_r_in = 44.14
steer_plate_slot_r_out = 54.14
steer_plate_extra_hole_r = 65.0   # twee gaten (m16_bolt_diameter) voor het UCFL207 lager
steer_plate_extra_hole_angle = 120.0

# plate_feet_stepper_motor: voet van de kingpin op de top plate (4x M8 op 50 x 50)
stepper_feet_size = 100
stepper_feet_thick = 5
stepper_feet_axle_clearance = 0.1

# stepper_motor_axle (kingpin)
stepper_axle_dia = 35
stepper_axle_length = 152   # lengte van het 35 mm deel
stepper_axle_spigot_dia = 20
stepper_axle_spigot_length = 5
stepper_axle_spigot_chamfer = 3
stepper_axle_stub_dia = 20
stepper_axle_stub_length = 20
stepper_axle_key_width = 5
stepper_axle_key_depth = 3
stepper_axle_key_length = 16

# flenslager UCFL207 (blauw), maten uit UCFL-207.stp
bearing_width = 90   # huis, dwars op de boutgaten
bearing_ear_dia = 31
bearing_bolt_pitch = 130
bearing_bolt_hole = 16
bearing_flange_thick = 14   # onder de boutkop
bearing_housing_height = 34
bearing_total_height = 44.4   # montagevlak -> einde binnenring
bearing_ring_dia = 48
bearing_ring_start = 1.5   # montagevlak -> begin binnenring
bearing_race_dia = 72
bearing_race_start = 9
bearing_race_len = 20

# klauwkoppeling D45 L66, 16 x 20 mm met spiebanen (buitenmaten echt, binnenmaten geschat)
coupling_dia = 45
coupling_len = 66
coupling_hub_len = 25
coupling_jaw_inner_dia = 24
coupling_leg_width = 10
coupling_spider_dia = 44
coupling_spider_hole = 18
coupling_axial_gap = 1
coupling_key_depth = 2.3   # diepte van de spiebaan in de naaf
coupling_gap = 1   # boven het lager en de schouder van de kingpin
stepper_plate_clearance = 4   # bovenkant koppeling -> bovenkant stappenmotorplaat

# planeetkast PX86 5:1, maten uit het STEP model
gearbox_size = 86
gearbox_len = 97
gearbox_flange_thick = 14   # onderste flens
gearbox_body_dia = 79
gearbox_motor_flange = 38   # bovenste vierkante deel
gearbox_pilot_dia = 73
gearbox_pilot_len = 3
gearbox_shaft_dia = 16
gearbox_shaft_len = 33   # vanaf het flensvlak
gearbox_hole_dist = 69.6

# NEMA34 motor, lengte van een 34HS59 closed loop (12 Nm), controleren op de echte motor
motor_size = 86
motor_len = 172
stepper_chamfer = 7

# draadstangen M10 die de stuurkop op het frame klemmen
rod_below_nut = 5
rod_above_nut = 45

# houten afstandsblokken op de achterste wielunits
spacer_block_width = 140   # langs x
spacer_block_length = 190   # langs y

# pootjes van de schakelkast (parts/cabinet_leg.scad): strip met 4 zettingen, twee per kast
cabinet_leg_thick = 4
cabinet_leg_width = 120   # breedte van de strip, langs de balken; blijft vrij van de bodemplaat (445 mm)
cabinet_leg_height = 100   # bovenkant balken -> onderkant kast
cabinet_leg_top_width = 170   # buitenmaat, onder de 178 mm diepe kast zodat de deur vrij draait
cabinet_leg_foot_length = 115   # buitenkant staander -> einde voet
cabinet_leg_bend_radius = 4   # binnenradius
cabinet_leg_k_factor = 0.4   # voor de uitslag, navragen bij het zetbedrijf
cabinet_leg_foot_slots = 4   # gleufgaten per voet
cabinet_leg_foot_pitch = grid_step / 2   # om en om op de balkgaten
cabinet_leg_foot_travel = 50   # ruimte voor de balk: 25 mm naar beide kanten
cabinet_leg_top_slot_x = 90   # afstand tussen de twee lange sleuven bovenin
cabinet_leg_top_travel = 85   # twee bouten per sleuf, ergens in deze lengte
cabinet_leg_top_bolts = (40, 5)   # kastbouten, van hart pootje naar het midden: 247,5 en 282,5
cabinet_leg_hex_size = 9   # zeskant over de platte kanten, past een tie-rip tot ongeveer 7 mm
cabinet_leg_hex_web = 10   # brug tussen twee gaten, hier gaat de tie-rip omheen
cabinet_leg_hex_rows = 4   # rijen boven elkaar in elke staander
cabinet_leg_hex_cols = 4   # gaten per rij
cabinet_leg_pos_y = chassis_length_min / 2 - bracket_top_hole_dist_y / 2 + grid_step / 4   # 287,5, bouten in balkgat 275 en 325

# GNSS antennes: ArduSimple Budget Survey Tripleband (AS-ANT3B-BUDSUR), 390 g, schroefdraad 5/8"-11 TPI
gnss_antenna_step = "AS-ANT3B-BUDSUR-L1L2L5-25SMA-00-R00.step"   # in openscad/imports, niet in git
gnss_antenna_url = "https://www.ardusimple.nl/wp-content/uploads/2024/08/" + gnss_antenna_step
gnss_antenna_bottom = -36.4   # onderkant in het STEP-model (as van de antenne = y)
# lasadapter: 5/8"-11 UNC bout (draad omhoog, in de antenne) kop op kop gelast op een M10 bout (draad omlaag)
unc58_dia = 15.875   # 5/8 inch
unc58_pitch = 25.4 / 11   # 11 gangen per inch = 2,309 mm
unc58_head_af = 23.81   # sleutelwijdte 15/16 inch
unc58_head_k = 9.92
unc58_length = 16   # draad in de antenne
gnss_bolt_length = 100   # M10 x 100 (onder de kop)
gnss_washer_dia = 20
gnss_washer_thick = 2
gnss_spacer = 40   # stukje koker 40x40x2 onder de adapter, anders raakt de antenne de bovenbalk en de boutkop
# linker uiteinden van de buitenste dwarsbalken; master (GPS1) achter, slave (GPS2) voor
gnss_x = -(chassis_width_max / 2 + upper_beam_offset_x + grid_step)   # -725, buitenste gat van de dwarsbalk
gnss_y = chassis_length / 2 + bracket_top_hole_dist_y / 2   # 575, voorste en achterste dwarsbalk

# inductiesensor per voorwiel: LJ8A3-2-Z/AX (M8x1, NPN NC, 2 mm, 6-36 V), maten niet nagemeten
induction_d = 8.0
induction_len = 45
induction_nut_af = 13
induction_nut_m = 4
induction_gap = 2   # sensorvlak boven de top plate
# Z-beugel, zelfde maten als parts/induction_sensor_plate.scad (buitenmaten)
induction_plate_thick = 5
induction_plate_edge = 95   # stuuras -> voorrand lagerplaat
induction_top_depth = 40
induction_drop = 80   # bovenkant lagerplaat -> onderkant onderbeen
induction_hole_x = -114 + induction_d / 2   # hart sensorgat vanaf de stuuras, x (- = links)
induction_hole_y = 120 - induction_d / 2   # hart sensorgat, naar voren
induction_hole_dia = 8.5   # M8 sensor
induction_hole_edge = 15   # hoek top plate -> vrije rand onderbeen
induction_left_edge = 15
induction_right_edge = 65
induction_notch_edge = 80
induction_notch_r = 5
induction_slot_w = 11


# =====================================================================
# Afgeleide waarden (zelfde logica als main_assembly_4wd.scad)
# =====================================================================
def _round_half_up(value):
    return math.floor(value + 0.5)


stappen_x = _round_half_up((chassis_width - chassis_width_min) / (2 * grid_step))
align_width = chassis_width_min + (stappen_x * (2 * grid_step))
stappen_y = _round_half_up((chassis_length - chassis_length_min) / (2 * grid_step))
align_length = chassis_length_min + (stappen_y * (2 * grid_step))

# lokale z (as = 0), na het stapelen van de lagen
z_top_plate_bot = arm_height
z_top_plate_top = bracket_top_z
z_lower_beam_bot = z_top_plate_top + steering_gap
z_lower_beam_top = z_lower_beam_bot + beam_profile
z_upper_beam_bot = z_lower_beam_top
z_upper_beam_top = z_upper_beam_bot + beam_profile

# stuurstapel (alleen voorwielen)
z_feet_top = z_top_plate_top + stepper_feet_thick
z_axle_shoulder = z_top_plate_top + stepper_axle_spigot_length + stepper_axle_length
z_axle_top = z_axle_shoulder + stepper_axle_stub_length
z_upper_plate_bot = z_lower_beam_top
z_upper_plate_top = z_upper_plate_bot + steer_plate_thick
z_lower_plate_top = z_lower_beam_bot
z_lower_plate_bot = z_lower_plate_top - steer_plate_thick
z_lower_bearing_end = z_lower_plate_bot - bearing_total_height   # moet boven z_feet_top blijven
z_upper_bearing_end = z_upper_plate_top + bearing_total_height
z_coupling_bot = max(z_upper_bearing_end, z_axle_shoulder) + coupling_gap
z_coupling_top = z_coupling_bot + coupling_len
z_stepper_plate_top = z_coupling_top + stepper_plate_clearance
z_stepper_plate_bot = z_stepper_plate_top - steer_plate_thick
z_gearbox_top = z_stepper_plate_top + gearbox_len
z_motor_top = z_gearbox_top + motor_len
