include <../config/parameters.scad>

// Cabinet leg: one strip with 4 bends. The feet stand on the two upper beams, the cabinet is bolted on top.
// Two per cabinet, four on the robot, all identical.
// Origin = centre of the leg, Z=0 is the underside of the feet (top of the beams). X = across the beams, Y = along them.

export_als_dxf = false;
if (export_als_dxf) {
    // Uitslag voor de laser, zetlijnen staan in de console
    cabinet_leg_flat();
} else {
    cabinet_leg();
}

leg_x_up       = cabinet_leg_top_width / 2;                     // outside of the upright
leg_bend       = cabinet_leg_thick + cabinet_leg_bend_radius;   // outside radius
leg_allowance  = PI / 2 * (cabinet_leg_bend_radius + cabinet_leg_k_factor * cabinet_leg_thick);
leg_top_flat   = cabinet_leg_top_width - 2 * leg_bend;          // straight lengths between the bends
leg_side_flat  = cabinet_leg_height - 2 * leg_bend;
leg_foot_flat  = cabinet_leg_foot_length - cabinet_leg_bend_radius;
leg_foot_start = leg_top_flat / 2 + 2 * leg_allowance + leg_side_flat;
leg_flat_length = 2 * (leg_foot_start + leg_foot_flat);

echo(str("Uitslag: ", leg_flat_length, " x ", cabinet_leg_width, " x ", cabinet_leg_thick, " mm"));
echo(str("Zetlijnen vanaf het midden: +/- ", leg_top_flat / 2 + leg_allowance / 2, " en +/- ",
         leg_foot_start - leg_allowance / 2));

module leg_slot(travel, along_x) {
    hull() for (s = [-1, 1])
        translate(along_x ? [s * travel / 2, 0] : [0, s * travel / 2]) circle(d = m10_bolt_diameter);
}

// foot_x = heart of the foot slots, measured from the centre
module leg_foot_slots(foot_x) {
    for (sx = [-1, 1], i = [0 : cabinet_leg_foot_slots - 1])
        translate([sx * foot_x, (i - (cabinet_leg_foot_slots - 1) / 2) * cabinet_leg_foot_pitch])
            leg_slot(cabinet_leg_foot_travel, true);
}

module leg_top_slots() {
    for (sx = [-1, 1])
        translate([sx * cabinet_leg_top_slot_x / 2, 0])
            leg_slot(cabinet_leg_top_travel, false);
}

module leg_bend_2d(quadrant) {
    intersection() {
        difference() {
            circle(r = leg_bend);
            circle(r = cabinet_leg_bend_radius);
        }
        rotate(quadrant) square(leg_bend);
    }
}

module leg_profile_half() {
    t = cabinet_leg_thick;
    translate([leg_x_up + cabinet_leg_bend_radius, 0]) square([leg_foot_flat, t]);
    translate([leg_x_up + cabinet_leg_bend_radius, leg_bend]) leg_bend_2d(180);
    translate([leg_x_up - t, leg_bend]) square([t, leg_side_flat]);
    translate([leg_x_up - leg_bend, cabinet_leg_height - leg_bend]) leg_bend_2d(0);
    translate([0, cabinet_leg_height - t]) square([leg_top_flat / 2, t]);
}

module cabinet_leg() {
    $fn = 96;
    h = 3 * cabinet_leg_thick;
    difference() {
        rotate([90, 0, 0])
            linear_extrude(cabinet_leg_width, center = true) {
                leg_profile_half();
                mirror([1, 0]) leg_profile_half();
            }
        linear_extrude(h, center = true) leg_foot_slots(upper_beam_offset_x);
        translate([0, 0, cabinet_leg_height]) linear_extrude(h, center = true) leg_top_slots();
    }
}

module cabinet_leg_flat() {
    $fn = 96;
    difference() {
        square([leg_flat_length, cabinet_leg_width], center = true);
        leg_foot_slots(leg_foot_start + upper_beam_offset_x - leg_x_up - cabinet_leg_bend_radius);
        leg_top_slots();
    }
}
