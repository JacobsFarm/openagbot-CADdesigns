// Induction sensor plate SIMPEL (PROTOTYPE, zetbank)
// Zelfde Z-beugel als induction_sensor_plate.scad, maar als één strook (140 breed)
// plaatstaal met twee kanten van 90 graden en links een uitsteeksel naar de sensor.
//
//   - Bovenbeen ligt op de stuurplaat, twee open sleuven schuiven om de twee
//     M10 draadeinden (100 mm h.o.h.); de bestaande moeren klemmen hem vast.
//   - Kant 1: 90 graden naar beneden langs de voorkant van plaat + balk.
//   - Kant 2: 90 graden naar buiten; het 12 mm sensorgat zit boven de linkerhoek
//     van de draaiende plaat (bracket_top_plate).
//
// Alle maten hieronder zijn BUITENMATEN van het gezette deel.
// Nog GEEN verwijzing naar config/parameters.scad.
// Oorsprong = stuuras, bovenkant stuurplaat. +X = voorkant, +Z = omhoog, -Y = links.

/* [Weergave] */
mode         = "3d";   // "3d" = gezet deel, "flat" = uitslag (2D, voor DXF/laser)
show_context = true;   // spookweergave van stuurplaat, draadeinden en draaiende plaat

/* [Plaat] */
t           = 5;       // plaatdikte staal
bend_r      = 5;       // binnenradius van de kant (ongeveer = t bij een V-matrijs van 8t)
k_factor    = 0.42;    // voor de uitslag; laat de zetter dit bevestigen

/* [Stuurplaat (plate_stepper_motor)] */
plate_edge_x = 95;     // stuuras -> voorrand stuurplaat
plate_thick  = 5;
plate_width  = 160;
rod_x        = 75;     // stuuras -> hart draadeinden
rod_spacing  = 100;    // h.o.h. de twee draadeinden
rod_slot_w   = 11;     // sleufbreedte voor M10

/* [Maten beugel] */
top_depth   = 40;      // bovenbeen: vanaf de binnenrand tot de plaatrand (buitenmaat = top_depth + t)
drop        = 80;      // bovenkant stuurplaat -> onderkant onderbeen
corner_x    = 120;     // stuuras -> hoek draaiende plaat, naar voren
corner_y    = -114;    // stuuras -> hoek draaiende plaat, links
sensor_hole = 12;      // sensor is 11.5 mm
hole_edge   = 15;      // hart sensorgat -> vrije rand onderbeen en -> linkerzijkant uitsteeksel
width       = 140;     // breedte strook, gecentreerd op de draadeinden (+-50), 20 mm voorbij elk boutgat
tab_gap     = 1;       // ruimte tussen kantzone 2 en het begin van het uitsteeksel

rot_plate_drop = 95;   // alleen voor de spookweergave (schatting)

// Afgeleide maten
y_left     = corner_y - hole_edge;               // linkerzijkant van het uitsteeksel
y_strip    = -width / 2;                         // linkerzijkant van de strook
x_in      = plate_edge_x - top_depth;           // binnenrand bovenbeen
x_out      = corner_x + hole_edge;               // vrije rand onderbeen
len_top    = plate_edge_x + t - x_in;            // buitenmaat bovenbeen
len_vert   = drop + t;                           // buitenmaat staand been
len_low    = x_out - plate_edge_x;               // buitenmaat onderbeen
ba         = PI / 2 * (bend_r + k_factor * t);   // bend allowance per kant
bd         = 2 * (bend_r + t) - ba;              // bend deduction per kant
flat_len   = len_top + len_vert + len_low - 2 * bd;
bend1      = len_top - (bend_r + t) + ba / 2;    // hart kantlijn 1 vanaf binnenrand bovenbeen
bend2      = flat_len - (len_low - (bend_r + t)) - ba / 2;
tab_s      = bend2 + ba / 2 + tab_gap;           // begin uitsteeksel in de uitslag
tab_len    = flat_len - tab_s;                   // breedte uitsteeksel (in X na zetten)
tab_x      = x_out - tab_len;                    // begin uitsteeksel in het gezette deel

echo(str("Uitslag: ", flat_len, " x ", width, " mm strook + uitsteeksel ", tab_len, " x ", y_strip - y_left, " mm, dikte ", t));
echo(str("Kantlijn 1 op ", bend1, " mm, kantlijn 2 op ", bend2, " mm (vanaf de rand met de sleuven)"));
echo(str("Buitenmaten na zetten: boven ", len_top, ", staand ", len_vert, ", onder ", len_low, " mm"));

if (mode == "flat") {
    induction_sensor_plate_simpel_flat();
} else {
    induction_sensor_plate_simpel();
    if (show_context) context();
}

// Gezet deel, scherpe hoeken (benadering van de echte kanten)
module induction_sensor_plate_simpel() {
    difference() {
        union() {
            // bovenbeen
            translate([x_in, y_strip, 0])               cube([len_top, width, t]);
            // staand been
            translate([plate_edge_x, y_strip, -drop])   cube([t, width, len_vert]);
            // onderbeen
            translate([plate_edge_x, y_strip, -drop])   cube([len_low, width, t]);
            // uitsteeksel naar links (alleen onderbeen, buiten de kantzone)
            translate([tab_x, y_left, -drop])           cube([tab_len, y_strip - y_left + 0.01, t]);
        }
        // open sleuven om de draadeinden
        for (s = [-1, 1])
            translate([0, s * rod_spacing / 2, -1])
                hull() {
                    translate([rod_x, 0, 0])            cylinder(d = rod_slot_w, h = t + 2, $fn = 32);
                    translate([x_in - rod_slot_w, 0, 0]) cylinder(d = rod_slot_w, h = t + 2, $fn = 32);
                }
        // sensorgat
        translate([corner_x, corner_y, -drop - 1]) cylinder(d = sensor_hole, h = t + 2, $fn = 48);
    }
}

// Uitslag (2D). X = ontwikkelde lengte vanaf de rand met de sleuven, Y = breedte.
module induction_sensor_plate_simpel_flat() {
    difference() {
        union() {
            translate([0, y_strip])      square([flat_len, width]);
            translate([tab_s, y_left])   square([tab_len, y_strip - y_left + 0.01]);
        }
        for (s = [-1, 1])
            translate([0, s * rod_spacing / 2])
                hull() {
                    translate([rod_x - x_in, 0])  circle(d = rod_slot_w, $fn = 32);
                    translate([-rod_slot_w, 0])   circle(d = rod_slot_w, $fn = 32);
                }
        translate([flat_len - hole_edge, corner_y]) circle(d = sensor_hole, $fn = 48);
    }
    // kantlijnen alleen in de preview
    for (b = [bend1, bend2])
        %translate([b - 0.25, y_left - 10]) square([0.5, width / 2 - y_left + 20]);
}

module context() {
    %translate([0, 0, -plate_thick / 2])
        cube([2 * plate_edge_x, plate_width, plate_thick], center = true);
    for (s = [-1, 1]) {
        %translate([rod_x, s * rod_spacing / 2, -40]) cylinder(d = 10, h = 80);
        %translate([rod_x, s * rod_spacing / 2, t]) cylinder(d = 19.6, h = 8, $fn = 6);
    }
    %translate([0, 0, -rot_plate_drop - 2])
        cube([2 * corner_x, 2 * abs(corner_y), 4], center = true);
    %translate([corner_x, corner_y, -rot_plate_drop + 3]) cylinder(d = 11.5, h = 60);
}
