// Induction sensor plate SIMPEL (PROTOTYPE, zetbank)
// Z-beugel uit één brede strook plaatstaal met twee kanten van 90 graden.
// Over de hele breedte even diep, zonder los uitsteeksel naar de sensor (dat brak af).
//
//   - Bovenbeen ligt op de stuurplaat, twee open sleuven schuiven om de twee
//     M10 draadeinden (100 mm h.o.h.); de bestaande moeren klemmen hem vast.
//   - Kant 1: 90 graden naar beneden langs de voorkant van plaat + balk.
//   - Kant 2: 90 graden naar buiten; het 12,5 mm sensorgat zit zo boven de linkerhoek
//     van de draaiende plaat (bracket_top_plate) dat de ronde sensorkop bij rechtuit
//     net helemaal op de punt valt (raakt beide randen van de plaat).
//
// Alle maten hieronder zijn BUITENMATEN van het gezette deel.
// Nog GEEN verwijzing naar config/parameters.scad.
// Oorsprong = stuuras, bovenkant stuurplaat. +X = voorkant, +Z = omhoog, -Y = links.

use <bracket_top_plate.scad>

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
sensor_hole = 12.5;    // gat in de plaat
sensor_d    = 11.5;    // gemeten diameter sensor
hole_edge   = 15;      // hoek draaiende plaat -> vrije rand onderbeen (voorkant)
left_edge   = 15;      // hart sensorgat -> linkerzijkant plaat
right_edge  = 65;      // hart -> rechterzijkant plaat, 15 mm voorbij het hart van de rechter sleuf
notch_edge  = 80;      // hart -> begin uitsparing linksboven, 15 mm voorbij het hart van de linker sleuf
notch_drop  = plate_thick; // uitsparing gelijk met de onderkant van de stuurplaat, balk past erboven
notch_r     = 5;       // afronding binnenhoek uitsparing, tegen inscheuren

/* [Versteviging onderste hoek, alleen 3D-print] */
reinforce   = true;    // false = kaal gezet deel; zit nooit in de uitslag
gusset      = 20;      // schuine vulling in de binnenhoek, hoogte en diepte
gusset_min  = 0;       // kleine vulling die ook achter de sensor doorloopt
nut_space_r = 22;      // vrije ruimte rond het sensorgat voor moer en sleutel

rot_plate_drop = 95;   // alleen voor de spookweergave (schatting)

// Afgeleide maten
hole_x     = corner_x - sensor_d / 2;            // sensorkop raakt de voorrand van de draaiende plaat
hole_y     = corner_y + sensor_d / 2;            // sensorkop raakt de linkerrand
y_left     = hole_y - left_edge;                 // linkerzijkant van de plaat
width      = right_edge - y_left;                // totale breedte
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
notch_s    = len_top - bd + t + notch_drop;      // onderkant uitsparing in de uitslag

echo(str("Uitslag: ", flat_len, " x ", width, " mm, dikte ", t));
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
            translate([x_in, y_left, 0])               cube([len_top, width, t]);
            // staand been
            translate([plate_edge_x, y_left, -drop])   cube([t, width, len_vert]);
            // onderbeen
            translate([plate_edge_x, y_left, -drop])   cube([len_low, width, t]);
            if (reinforce) corner_gusset();
        }
        // open sleuven om de draadeinden
        for (s = [-1, 1])
            translate([0, s * rod_spacing / 2, -1])
                hull() {
                    translate([rod_x, 0, 0])            cylinder(d = rod_slot_w, h = t + 2, $fn = 32);
                    translate([x_in - rod_slot_w, 0, 0]) cylinder(d = rod_slot_w, h = t + 2, $fn = 32);
                }
        // uitsparing linksboven: bovenbeen weg en staand been verlaagd
        translate([x_in - 1, 0, 0]) rotate([90, 0, 90])
            linear_extrude(len_top + 2) translate([-notch_edge, -notch_drop]) notch_2d();
        // sensorgat
        translate([hole_x, hole_y, -drop - 1]) cylinder(d = sensor_hole, h = t + 2, $fn = 48);
    }
}

// Schuine vulling tussen staand been en onderbeen, over de hele breedte
module corner_gusset() {
    difference() {
        gusset_bar(gusset);
        translate([hole_x, hole_y, -drop]) cylinder(r = nut_space_r, h = drop, $fn = 96);
    }
    gusset_bar(gusset_min);
}

module gusset_bar(g) {
    translate([plate_edge_x + t - 0.01, y_left + width, -drop + t - 0.01])
        rotate([90, 0, 0]) linear_extrude(width) polygon([[0, 0], [g, 0], [0, g]]);
}

// Uitsparing met de afgeronde binnenhoek op de oorsprong, loopt naar -X en +Y
module notch_2d() {
    hull() {
        translate([-notch_r, notch_r]) circle(r = notch_r, $fn = 48);
        translate([-200, 0])           square([1, 200]);
        translate([-200, 199])         square([200, 1]);
    }
}

// Uitslag (2D). X = ontwikkelde lengte vanaf de rand met de sleuven, Y = breedte.
module induction_sensor_plate_simpel_flat() {
    difference() {
        translate([0, y_left]) square([flat_len, width]);
        for (s = [-1, 1])
            translate([0, s * rod_spacing / 2])
                hull() {
                    translate([rod_x - x_in, 0])  circle(d = rod_slot_w, $fn = 32);
                    translate([-rod_slot_w, 0])   circle(d = rod_slot_w, $fn = 32);
                }
        translate([notch_s, -notch_edge]) rotate(90) notch_2d();
        translate([flat_len - (x_out - hole_x), hole_y]) circle(d = sensor_hole, $fn = 48);
    }
    // kantlijnen alleen in de preview
    for (b = [bend1, bend2])
        %translate([b - 0.25, y_left - 10]) square([0.5, width + 20]);
}

module context() {
    %translate([0, 0, -plate_thick / 2])
        cube([2 * plate_edge_x, plate_width, plate_thick], center = true);
    for (s = [-1, 1]) {
        %translate([rod_x, s * rod_spacing / 2, -40]) cylinder(d = 10, h = 80);
        %translate([rod_x, s * rod_spacing / 2, t]) cylinder(d = 19.6, h = 8, $fn = 6);
    }
    // echte draaiende plaat, wiel rechtuit
    %translate([0, 0, -rot_plate_drop - 2]) rotate([0, 0, 90]) bracket_top_plate();
    %translate([hole_x, hole_y, -rot_plate_drop + 3]) cylinder(d = sensor_d, h = 60);
}
