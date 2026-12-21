include <../config/parameters.scad>

// Plate stepper motor: carries the NEMA34 + gearbox on top of the front wheel steering.
// Origin = centre of the motor opening, plate centred on Z=0.

export_als_dxf = false;
if (export_als_dxf) {
    // 2D DXF weergave
    projection(cut = false)
        plate_stepper_motor();
} else {
    // 3D weergave
    plate_stepper_motor();
}

module plate_stepper_motor() {
    $fn = 96;
    h = steer_plate_thick + 10;
    difference() {
        // Basisplaat
        cube([steer_plate_length, steer_plate_width, steer_plate_thick], center = true);

        // Centrale opening voor de planeetkast
        cylinder(d = steer_plate_center_hole, h = h, center = true);

        // 4 radiale sleuven voor de motorbouten
        for (a = [45 : 90 : 315])
            rotate([0, 0, a])
                hull()
                    for (r = [steer_plate_slot_r_in, steer_plate_slot_r_out])
                        translate([r, 0, 0])
                            cylinder(d = steer_plate_slot_width, h = h, center = true);

        // 4 M10 bevestigingsgaten
        for (x = [-1, 1], y = [-1, 1])
            translate([x * steer_plate_hole_dist_x / 2, y * steer_plate_hole_dist_y / 2, 0])
                cylinder(d = m10_bolt_diameter, h = h, center = true);

        // 2 M16 gaten
        for (a = [steer_plate_extra_hole_angle, steer_plate_extra_hole_angle + 180])
            translate([steer_plate_extra_hole_r * cos(a), steer_plate_extra_hole_r * sin(a), 0])
                cylinder(d = m16_bolt_diameter, h = h, center = true);
    }
}
