// DIN rail wall clamp - parametric rebuild of DIN_RAIL_Wall_Clamp.stl
//
// The 35 mm DIN rail (TH35-7.5) slides along Z through a top-hat shaped slot.
// By default the block is solid and a round bolt hole runs from the front face (x = -6.85)
// to the back face (x = +21.15), through the rail slot and the slot in the rail web.
// The original had a head pocket from the front (plugged by DIN_RAIL_Wall_Clamp_COVER.stl)
// and a 5 x 15 mm slot in the back: pocket = true, hole_w = 5, hole_len = 15.
//
// Coordinates match the original STL, so both can be overlaid for comparison.
// Print orientation: as modelled, Z = 12 mm up.
//
// Change from the original: the four bends of the rail slot are widened by
// `corner_extra` on each side (with a short taper into the straight parts), so
// the bends of a real rail, which are rarely exactly the modelled radius, no
// longer bind. corner_extra = 0 gives the original slot back.

/* [Rail slot] */
slot_w       = 1.2;    // slot width on the straight parts (rail sheet 1.0 + 0.2)
corner_extra = 0.3;    // extra width per side in the bends (0 = original)
corner_taper = 1.5;    // length over which the extra width runs out into the straights
bend_r       = 1.5;    // bend radius of the rail centre line
web_x        = 3.25;   // centre line of the rail web (back of the rail)
flange_x     = -3.25;  // centre line of the rail flanges (7.5 rail depth - 1.0 sheet)
side_y       = 13.0;   // centre line of the rail side walls (27 web width - 1.0 sheet)/2
flange_end   = 17.6;   // end of the flange slot (35 mm rail + 0.2)
slot_chamfer = 0.5;    // entry chamfer of the slot, top and bottom

/* [Body] */
x_min        = -6.85;
x_max        = 21.15;
half_y       = 21.6;
height       = 12.0;   // original thickness along the rail (Z)
extra_h      = 0;      // extra thickness on top (+Z), e.g. 6 = 50 % thicker
extra_bottom = 0;      // extra thickness below the bolt hole (-Z); hole centre ends up at height/2 + extra_bottom from the bottom
corner_cut   = 3.0;    // chamfer on the two front vertical corners
edge_chamfer = 0.5;    // chamfer on the top and bottom outer edges

/* [Screw pocket] */
pocket         = false; // false = no head pocket: solid block, bolt hole runs front to back (true = original pocket)
pocket_w      = 9.0;   // obround pocket for the screw head (along Z)
pocket_len     = 19.0;  // along Y
pocket_end_x   = 15.15; // pocket depth from the front face
pocket_chamfer = 0.4;
hole_w         = 5.8;   // bolt hole (along Z)
hole_len       = 5.8;   // along Y; = hole_w gives a round hole, 15 with hole_w 5 gives the original slot

$fn = 64;
eps = 0.01;

// ---------- 2D ----------

total_h = height + extra_h + extra_bottom;
hole_z  = extra_bottom + height / 2;   // centre of the screw pocket and bolt hole
y_lo = -half_y;
y_hi =  half_y;

module body_2d(shrink = 0) {
    offset(delta = -shrink)
        polygon([
            [x_min, y_lo + corner_cut], [x_min + corner_cut, y_lo],
            [x_max, y_lo], [x_max, y_hi],
            [x_min + corner_cut, y_hi], [x_min, y_hi - corner_cut]
        ]);
}

// Annular sector between angles a0..a1 (degrees) around c.
module arc_band(c, r_in, r_out, a0, a1) {
    n = 32;
    translate(c) polygon(concat(
        [for (i = [0:n]) let(a = a0 + (a1 - a0) * i / n) r_out * [cos(a), sin(a)]],
        [for (i = [n:-1:0]) let(a = a0 + (a1 - a0) * i / n) max(r_in, 0) * [cos(a), sin(a)]]
    ));
}

// Taper from the widened bend back to the straight slot width.
// p = tangent point on the centre line, d = unit direction along the straight, away from the bend.
module taper(p, d) {
    n = [-d[1], d[0]];
    w0 = slot_w / 2 + corner_extra;
    w1 = slot_w / 2;
    q = p + d * corner_taper;
    polygon([p + n * w0, q + n * w1, q - n * w1, p - n * w0]);
}

// Slot for one half (y >= 0); mirrored for the other.
module slot_half_2d() {
    h  = slot_w / 2;
    ca = [web_x - bend_r, side_y - bend_r];     // bend web -> side wall
    cb = [flange_x + bend_r, side_y + bend_r];  // bend side wall -> flange
    // straights
    translate([web_x - h, -eps]) square([slot_w, ca[1] + eps]);              // web
    translate([cb[0], side_y - h]) square([ca[0] - cb[0], slot_w]);         // side wall
    translate([flange_x - h, cb[1]]) square([slot_w, flange_end - cb[1]]);  // flange
    // bends, widened by corner_extra
    e = h + corner_extra;
    arc_band(ca, bend_r - e, bend_r + e, -1, 91);
    arc_band(cb, bend_r - e, bend_r + e, 179, 271);
    if (corner_extra > 0) {
        taper([web_x, ca[1]], [0, -1]);
        taper([ca[0], side_y], [-1, 0]);
        taper([cb[0], side_y], [1, 0]);
        taper([flange_x, cb[1]], [0, 1]);
    }
}

module slot_2d() {
    slot_half_2d();
    mirror([0, 1]) slot_half_2d();
}

module obround_yz(w, len) {
    // obround in the (y, z) plane, centred on z = hole_z, long along y
    hull() for (s = [-1, 1])
        translate([0, s * (len - w) / 2]) circle(d = w);
}

// ---------- 3D ----------

module body() {
    hull() {
        translate([0, 0, 0]) linear_extrude(total_h) body_2d(edge_chamfer);
        translate([0, 0, edge_chamfer]) linear_extrude(total_h - 2 * edge_chamfer) body_2d();
    }
}

module slot_cut() {
    translate([0, 0, -1]) linear_extrude(total_h + 2) slot_2d();
    // stepped entry chamfer (steps are finer than a print layer)
    steps = 6;
    for (i = [0:steps - 1]) {
        g = slot_chamfer * (1 - i / steps);
        dz = slot_chamfer / steps;
        translate([0, 0, i * dz - eps]) linear_extrude(dz + 2 * eps) offset(delta = g) slot_2d();
        translate([0, 0, total_h - (i + 1) * dz - eps]) linear_extrude(dz + 2 * eps) offset(delta = g) slot_2d();
    }
}

// along +X, profile in YZ
module x_prism(x0, x1, w, len, grow = 0) {
    translate([x0, 0, hole_z]) rotate([0, 90, 0])
        linear_extrude(x1 - x0) offset(delta = grow) obround_yz(w, len);
}

module pocket_cut() {
    if (pocket) {
        // screw-head pocket from the front face, with entry chamfer
        x_prism(x_min - 1, pocket_end_x, pocket_w, pocket_len);
        hull() {
            x_prism(x_min - eps, x_min + eps, pocket_w, pocket_len, pocket_chamfer + eps);
            x_prism(x_min + pocket_chamfer, x_min + pocket_chamfer + eps, pocket_w, pocket_len);
        }
    }
    // bolt hole (round when hole_len = hole_w): through the back face, or front to back without pocket
    x_prism(pocket ? pocket_end_x - eps : x_min - 1, x_max + 1, hole_w, hole_len);
}

difference() {
    body();
    slot_cut();
    pocket_cut();
}
