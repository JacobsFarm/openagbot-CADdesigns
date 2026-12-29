include <../config/parameters.scad>

// Plate feet stepper motor: foot of the kingpin, bolts on the 4 centre holes of the bracket top plate.
// The spigot of stepper_motor_axle is welded into the centre hole.
// Origin = centre of the plate, plate centred on Z=0.

export_als_dxf = false;
if (export_als_dxf) {
    // 2D DXF weergave
    projection(cut = false)
        plate_feet_stepper_motor();
} else {
    // 3D weergave
    plate_feet_stepper_motor();
}

module plate_feet_stepper_motor() {
    $fn = 96;
    h = stepper_feet_thick + 10;
    difference() {
        // Basisplaat
        cube([stepper_feet_size, stepper_feet_size, stepper_feet_thick], center = true);

        // Middengat voor de laspen van de as
        cylinder(d = stepper_axle_spigot_dia + stepper_feet_axle_clearance, h = h, center = true);

        // 4 M8 gaten, zelfde patroon als de centrumgaten in bracket_top_plate
        for (x = [-1, 1], y = [-1, 1])
            translate([x * bracket_top_hole_distance_centrum_holes / 2,
                       y * bracket_top_hole_distance_centrum_holes / 2, 0])
                cylinder(d = m8_bolt_diameter, h = h, center = true);
    }
}
