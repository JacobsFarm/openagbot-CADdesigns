// Induction sensor plate, 3D-printversie (passen en proberen, niet de definitieve beugel).
// Zelfde maten als induction_sensor_plate.scad, plus een schuine vulling in de onderste hoek en een ruimer sensorgat.
// Staat op de rechter zijkant op het printbed: geen support, de lagen lopen door het Z-profiel.
include <induction_sensor_plate.scad>

mode         = "print";   // "print" = liggend voor de STL, "mounted" = zoals op de robot
show_context = false;
sensor_hole  = 8.7;       // gat van de stalen versie (8,5) plus 0,2 printspeling

/* [Versteviging onderste hoek] */
gusset      = 20;      // schuine vulling in de binnenhoek, hoogte en diepte
nut_space_r = 14;      // vrije ruimte rond het sensorgat voor moer en sleutel

if (mode == "print") {
    translate([0, 0, right_edge]) rotate([-90, 0, 0]) induction_sensor_plate_print();
} else {
    induction_sensor_plate_print();
}

module induction_sensor_plate_print() {
    induction_sensor_plate_simpel();
    corner_gusset();
}

// Schuine vulling tussen staand been en onderbeen, over de hele breedte, vrij rond de sensormoer
module corner_gusset() {
    difference() {
        translate([plate_edge_x + t - 0.01, y_left + width, -drop + t - 0.01])
            rotate([90, 0, 0]) linear_extrude(width) polygon([[0, 0], [gusset, 0], [0, gusset]]);
        translate([hole_x, hole_y, -drop]) cylinder(r = nut_space_r, h = drop, $fn = 96);
    }
}
