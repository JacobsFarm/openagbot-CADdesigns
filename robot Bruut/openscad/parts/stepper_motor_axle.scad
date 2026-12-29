include <../config/parameters.scad>

// Stepper motor axle (kingpin): steering shaft of a front wheel, runs in the UCFL207 flange bearings.
// The bottom spigot is welded into plate_feet_stepper_motor, the top stub with keyway goes into the jaw coupling.
// Origin = underside of the spigot (= underside of the feet plate), shaft along +Z.

stepper_motor_axle();

module stepper_motor_axle() {
    $fn = 96;
    seat_z = stepper_axle_spigot_length;
    stub_z = seat_z + stepper_axle_length;
    color("silver") {
        // Laspen met afschuining
        cylinder(d1 = stepper_axle_spigot_dia - 2 * stepper_axle_spigot_chamfer,
                 d2 = stepper_axle_spigot_dia, h = stepper_axle_spigot_chamfer);
        translate([0, 0, stepper_axle_spigot_chamfer])
            cylinder(d = stepper_axle_spigot_dia, h = seat_z - stepper_axle_spigot_chamfer);

        // Lagerzitting
        translate([0, 0, seat_z])
            cylinder(d = stepper_axle_dia, h = stepper_axle_length);

        // Astap met spiebaan voor de koppeling
        translate([0, 0, stub_z])
            difference() {
                cylinder(d = stepper_axle_stub_dia, h = stepper_axle_stub_length);
                translate([0, 0, stepper_axle_stub_length / 2])
                    axle_keyway();
            }
    }
}

// Gefreesde spiebaan met ronde uiteinden, aan de +X kant
module axle_keyway() {
    end_z = (stepper_axle_key_length - stepper_axle_key_width) / 2;
    hull()
        for (z = [-end_z, end_z])
            translate([stepper_axle_stub_dia / 2 - stepper_axle_key_depth, 0, z])
                rotate([0, 90, 0])
                    cylinder(d = stepper_axle_key_width, h = stepper_axle_stub_dia);
}
