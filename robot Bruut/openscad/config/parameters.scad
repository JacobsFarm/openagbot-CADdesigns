// Global Chassis Dimensions
chassis_width = 1050; //kies een veelvoud van 50  
chassis_length = 1000; //kies een veelvoud van 50

// --- Modulair Gatenpatroon (Grid) ---
grid_step = 50; // Universele stapgrootte voor alle gaten

// bolt diameters
m16_bolt_diameter = 17;   //dikte van de gaten van m16 bout (ISO 273 fijn)
m12_bolt_diameter = 12.4; //dikte van de gaten van m12 bout
m10_bolt_diameter = 10.4; //dikte van de gaten van m10 bout
m8_bolt_diameter = 8.4; //dikte van de gaten van m8 bout  
m6_bolt_diameter = 6.4; //dikte van de gaten van m6 bout  


// --- Bereiken (Ranges) voor de Robot Afmetingen ---
// Bereik voor de BREEDTE 
chassis_width_min = 350;
chassis_width_max = 1050;

// Bereik voor de LENGTE 
chassis_length_min = 700;
chassis_length_max = 1100;

// Bereik voor de BASE PLATE 
base_length_min = 800;
base_length_max = 1300;

// Beam Profile (Purchased Part)
beam_profile = 40;
beam_thickness = 2;    
beam_length_1 = 1500;   // onderste balken, dwars
beam_length_2 = 1300;   // bovenste balken, in de lengte
upper_beam_offset_x = 150;   // hart wiel -> hart bovenste balk (stuurkop zit ertussen)
beam_1_hole_max_x = chassis_width_max / 2 + upper_beam_offset_x + grid_step;   // buitenste gat onderste balk

// Upright & Cover
base_plate_length = 1300;
connect_plate_thick = 5; 
upright_height = 500;
top_side_width = 60;
cover_thick = 5;
cover_clearance = 10;  
cover_overlap = 10;
cover_total_height = 530; 
hole_distance_cover = 30;

// Resolution & Preview
$fn = 60; 
exploded_view = false; 
explosion_dist = 800; 

// Motor & Wheel Data
tire_dia = 430;
tire_width = 100;
hub_dia = 160;
hub_width = 140; //specs from Quinder are: Fork width for mounting: 138mm
axle_dia = 10.2; //specs from Quinder are: Mounting hole: max 10.2mm, zou iets strakker mogen naar 10.1mm, 10.2 nog wat spelling
bolt_dia = 14.2;

// Bracket Geometry universal
bracket_thick = 4;
bracket_bolt_diameter = 10.4; //dikte van de gaten van gaten van de wiel_bracket  
bracket_m8_bolt_diameter = 8.4; //dikte van de gaten van m8 bout  
tire_clearance = 130;      
side_plate_top_width = 240;
side_plate_width = 240;

//Side plate
axle_bottom_dist = 35;
extra_space_bracket = 40;
side_hole_start_from_bottom = 20; 
side_hole_pitch = 100; 

tab_length = 40;         // Lengte van de nok/sleuf
tab_offset_y = 40;       // Positie vanaf het midden over de Y-as (uit elkaar)
laser_tolerance = 1.0;   // Extra snijspeling zodat het makkelijk in elkaar schuift

//top plate
bracket_top_hole_dist_x = 100; // De totale gewenste afstand over de X-as veelvoud van 50 maken
bracket_top_hole_dist_y = 150; // De totale gewenste afstand over de Y-as veelvoud van 50 maken
bracket_top_hole_distance_centrum_holes = 50; //De afstand van centrum gat tot centrum gat in het hart

arm_height = (tire_dia / 2) + tire_clearance;
inner_width = hub_width;
bracket_total_width = inner_width + (extra_space_bracket*2) + (2 * bracket_thick);
bracket_top_z = arm_height + bracket_thick;

// Axle bracket
axle_hex_width = 110;          
axle_hex_height = 40;
axle_hex_straight_part = 30;   
axle_bracket_thickness = 4;    

axle_hole_diameter = 10.3; //Dikte van het gaten in de axle_bracket
axle_hole_distance = 40; //hoogte vanaf de onderkant tot de wiel ophanging

axle_flat_width = axle_dia; // Gebruikt 10.3 uit parameters 
axle_round_dia = bolt_dia;  // Gebruikt 14.2 uit parameters

// --- Plate stepper motor (steering, NEMA34 + planetary gearbox, parts/plate_stepper_motor.scad) ---
// Bolt holes: m10_bolt_diameter, pattern = bracket top plate turned 90 degrees
steer_plate_length           = bracket_top_hole_dist_y + beam_profile; // 190, along X
steer_plate_width            = 160;    // along Y
steer_plate_thick            = 5;
steer_plate_hole_dist_x      = bracket_top_hole_dist_y; // 150, same pattern as the bracket top plate
steer_plate_hole_dist_y      = bracket_top_hole_dist_x; // 100
steer_plate_center_hole      = 73.5;   // opening for the 73 mm centring boss (PX86 gearbox / NEMA34)
steer_plate_slot_width       = 7;      // NEMA34 bolt slots on the diagonals
steer_plate_slot_r_in        = 44.14;  // radius of the inner slot end (slot centre line)
steer_plate_slot_r_out       = 54.14;  // radius of the outer slot end (slot centre line)
steer_plate_extra_hole_r     = 65;     // two M16 holes (m16_bolt_diameter), diametrically opposite
steer_plate_extra_hole_angle = 120;    // degrees; second hole at +180

// --- Stepper motor axle (kingpin, parts/stepper_motor_axle.scad) ---
// Turned from round 35 steel: weld spigot at the bottom, 35 mm bearing seat, 20 mm stub with keyway on top
stepper_axle_dia             = 35;     // bearing seat, UCFL207 bore
stepper_axle_length          = 152;    // length of the 35 mm part
stepper_axle_spigot_dia      = 20;     // drops into the centre hole of the feet plate
stepper_axle_spigot_length   = 5;      // equal to stepper_feet_thick, flush with the underside
stepper_axle_spigot_chamfer  = 3;      // 45 degrees, room for the weld
stepper_axle_stub_dia        = 20;     // 16 x 20 jaw coupling D45 L66: 16 mm on the PX86 shaft, 20 mm here
stepper_axle_stub_length     = 20;
stepper_axle_key_width       = 5;      // keyway for a 5 x 5 key, same key as the PX86 shaft
stepper_axle_key_depth       = 3;      // depth in the shaft, measured from the outside
stepper_axle_key_length      = 16;     // total length with the round ends, centred on the stub

// --- Plate feet stepper motor (parts/plate_feet_stepper_motor.scad) ---
// Bolts on the 4 centre holes of the bracket top plate: m8_bolt_diameter, bracket_top_hole_distance_centrum_holes
stepper_feet_size            = 100;    // square plate
stepper_feet_thick           = 5;
stepper_feet_axle_clearance  = 0.1;    // on the diameter, centre hole = stepper_axle_spigot_dia + clearance

// --- Cabinet leg (parts/cabinet_leg.scad) ---
// One strip with 4 bends, two per VEVOR 60 x 60 x 20 cabinet: feet on the two upper beams, cabinet bolted on top
cabinet_leg_thick          = 4;
cabinet_leg_width          = 120;    // width of the strip, along the beams; stays clear of the 445 mm floor plate
cabinet_leg_height         = 100;    // top of the beams -> underside of the cabinet
cabinet_leg_top_width      = 170;    // outside, under the 178 mm deep body so the door swings free
cabinet_leg_foot_length    = 115;    // outside of the upright -> end of the foot
cabinet_leg_bend_radius    = 4;      // inside radius
cabinet_leg_k_factor       = 0.4;    // for the flat length, check with the bending shop
cabinet_leg_foot_slots     = 4;      // slots per foot
cabinet_leg_foot_pitch     = grid_step / 2; // every second slot lines up with the beam holes
cabinet_leg_foot_travel    = 50;     // room for the beam: 25 mm to both sides of upper_beam_offset_x
cabinet_leg_top_slot_x     = 90;     // distance between the two long slots in the top, across the cabinet
cabinet_leg_top_travel     = 85;     // two bolts per slot, anywhere along this length
cabinet_leg_hex_size = 9;   // zeskant over de platte kanten, past een tie-rip tot ongeveer 7 mm
cabinet_leg_hex_web = 10;   // brug tussen twee gaten, hier gaat de tie-rip omheen
cabinet_leg_hex_rows = 4;   // rijen boven elkaar in elke staander
cabinet_leg_hex_cols = 4;   // gaten per rij
cabinet_leg_pos_y          = chassis_length_min / 2 - bracket_top_hole_dist_y / 2 + grid_step / 4; // 287.5, bolts in beam holes 275 and 325

// --- Caster Wheel Parameters ---
bracket_width            = 80;  
bracket_thickness        = 4;
caster_wheel_axle_width  = 130;   
caster_wheel_axle_diameter = 20;
bracket_axle_hole_diameter = 10.4;

pivot_cylinder_dia       = 30;  
pivot_cylinder_height    = 100;  

outer_cylinder_thickness = 5;   
outer_cylinder_height    = 60;  
outer_cylinder_z_offset  = 33;   
kap_speling              = 1;   

tube_width               = 35;  
tube_thickness           = 2;   
tube_length              = 400;
tube_length_min          = 240;

