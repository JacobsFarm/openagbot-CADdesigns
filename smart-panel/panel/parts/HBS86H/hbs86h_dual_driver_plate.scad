// ==========================================
// MONTAGEPLAAT VOOR 2x HBS86H STAPPENMOTOR DRIVER (STAAND)
// ==========================================
// De twee drivers staan overeind op hun lange zijkant (150 lang,
// 54.5 dik, 108.9 hoog), naast elkaar. Elke driver wordt vastgezet met
// 2x M4 door de twee U-slots in de onderwand (een aan elk uiteinde),
// in een M4x10 inzetmoer (heat-set insert) in de plaat.
// Tussen de twee drivers zitten 2x M5 bouten (gat 5.5 mm) waarmee de
// plaat op het frame wordt gezet, met een verzinking voor een M5 ring
// (16 mm x 2 mm) zodat de ring vlak ligt.
//
// Maten uit het fabrieksmodel in deze map (HBS86H Stepper Motor Driver.step):
//   - staand: 150 lang x 108.9 hoog; voetafdruk op de plaat 52.5 dik,
//     de ventilator steekt daarboven (vanaf ~20 mm hoogte) nog 2 mm uit
//   - onderwand 3.5 mm dik met 2 U-slots Ø5.4, h.o.h. 139.4 mm
//   - slotmidden 5.3 mm vanaf het uiteinde, 37.5 mm vanaf de koelribzijde
// Meet de echte driver na voordat je print.

// *** WEERGAVE ***
toon_drivers = true;        // fabrieks-STL als transparante referentie (alleen preview, F5)

// *** DRIVER (HBS86H, staand) ***
drv_l  = 150.0;             // lengte (X)
drv_d  = 52.5;              // dikte voetafdruk op de plaat (Y), zonder ventilator
gat_x1 = 5.3;               // M4 slotmidden vanaf linkeruiteinde
gat_x2 = 144.7;             // M4 slotmidden vanaf linkeruiteinde (h.o.h. 139.4)
gat_y  = 37.5;              // M4 slotmidden vanaf koelribzijde

// *** PLAAT ***
rand         = 5;           // rand rondom de drivers
tussenruimte = 16.5;        // ruimte tussen de voetafdrukken = verzinking M5 ring (drivers tot aan de ringrand)
                            // (ventilator van de achterste driver houdt dan 14.5 mm lucht)
plaat_dikte  = 12;          // >= insert lengte + vloer
hoek_r       = 6;           // afronding plaathoeken

// *** M4 INSERTS ***
insert_d    = 4.8;          // gat voor M4x10 insert, loopt recht door de hele plaat

// *** M5 BOUTEN + RING ***
m5_d      = 5.5;            // doorgaand gat M5
ring_d    = 16.5;           // verzinking voor M5 ring 16 mm (+0.5 speling)
ring_diep = 2.2;            // ring 2 mm (+0.2 zodat hij net verzonken ligt)
m5_x      = [30, 120];      // X-posities M5 vanaf linkeruiteinde driver

$fn = 64;

// ---------- afgeleide maten ----------
plaat_x = drv_l + 2*rand;
plaat_y = 2*drv_d + tussenruimte + 2*rand;
drv_y   = [rand, rand + drv_d + tussenruimte];   // koelribzijde per driver
m5_y    = rand + drv_d + tussenruimte/2;         // midden van de tussenruimte

module afgeronde_plaat(x, y, z, r) {
    hull() for (px = [r, x - r], py = [r, y - r])
        translate([px, py, 0]) cylinder(r = r, h = z);
}

module m4_insert_gat() {
    // recht doorlopend gat, insert van boven
    translate([0, 0, -1]) cylinder(d = insert_d, h = plaat_dikte + 2);
}

module m5_gat() {
    translate([0, 0, -1]) cylinder(d = m5_d, h = plaat_dikte + 2);
    translate([0, 0, plaat_dikte - ring_diep]) cylinder(d = ring_d, h = ring_diep + 1);
}

module plaat() {
    difference() {
        afgeronde_plaat(plaat_x, plaat_y, plaat_dikte, hoek_r);
        for (dy = drv_y, gx = [gat_x1, gat_x2])
            translate([rand + gx, dy + gat_y, 0]) m4_insert_gat();
        for (mx = m5_x)
            translate([rand + mx, m5_y, 0]) m5_gat();
    }
}

plaat();

// Fabrieks-STL: lokale y (hoogte) wijst naar beneden, onderwand (y=97.5) op de plaat,
// lokale z (dikte) langs Y, koelribben (z=-21.5) op drv_y, ventilator steekt 2 mm verder uit.
if (toon_drivers)
    for (dy = drv_y)
        %translate([rand + 8.75, dy + 21.5, plaat_dikte + 97.5])
            rotate([-90, 0, 0])
                import("HBS86H Stepper Motor Driver.stl");

echo(str("Plaat: ", plaat_x, " x ", plaat_y, " x ", plaat_dikte, " mm"));
