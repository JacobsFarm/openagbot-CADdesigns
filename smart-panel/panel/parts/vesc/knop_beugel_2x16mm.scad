// ==========================================
// L-BEUGEL VOOR 2 DRUKKNOPPEN (Ø16 mm)
// ==========================================
// Zijplaat met twee Ø16 mm gaten (met speling) voor de drukknoppen, op een voet
// met twee gaten voor M4 heat inserts (Ø4.8, zelfde maat als dins_clip_m4_insert).
// De insert-gaten liggen op pitch 46 mm, gelijk aan de gaten in de DIN rail clip.
//
// Export:
//   "C:/Program Files/OpenSCAD/openscad.com" -o knop_beugel_2x16mm.stl knop_beugel_2x16mm.scad
//
// Printen: zoals hij staat (voet plat op het bed, zijplaat staat rechtop).

// --- Algemeen ---
breedte      = 60;    // Breedte van de beugel (X), zelfde lengte als de DIN clip
$fn          = 96;

// --- Voet (ligt plat) ---
voet_diepte  = 28;    // Diepte voet (Y), incl. zijplaat (breder dan de 12 mm DIN clip, voor stabiliteit)
voet_dikte   = 6;     // Dik genoeg voor een M4 heat insert

// M4 heat inserts in de voet
insert_D     = 4.8;   // Gat voor M4 heat insert (4.4 = doorvoergat voor een M4 bout)
insert_pitch = 46;    // Hart-op-hart, gelijk aan de DIN rail clip (x = ±23)
insert_y     = 16;    // Afstand vanaf de achterkant (buitenkant zijplaat) tot hart gat

// --- Zijplaat (staat rechtop) ---
plaat_dikte  = 4;     // Dikte zijplaat (drukknop-moer moet er nog op passen)
plaat_hoogte = 55;    // Totale hoogte vanaf de onderkant voet

// Gaten voor de drukknoppen
knop_D       = 16.4;  // Ø16 mm drukknop + 0.4 mm speling
knop_pitch   = 28;    // Hart-op-hart van de twee knoppen
knop_z       = 38;    // Hoogte hart knopgat vanaf de onderkant voet

// --- Versterking ---
schoren      = true;  // Driehoekige schoren aan beide zijkanten
schoor_dikte = 3;     // Dun genoeg dat een M4 boutkop naast de schoor past
schoor_voet  = 18;    // Lengte schoor langs de voet
schoor_hoog  = 20;    // Hoogte schoor langs de zijplaat

// ==========================================

module schoor() {
    // Driehoek in het YZ-vlak, in de hoek tussen voet en zijplaat
    rotate([90, 0, 90])
        linear_extrude(schoor_dikte)
            polygon([[plaat_dikte, voet_dikte],
                     [plaat_dikte + schoor_voet, voet_dikte],
                     [plaat_dikte, voet_dikte + schoor_hoog]]);
}

difference() {
    union() {
        // Voet
        cube([breedte, voet_diepte, voet_dikte]);
        // Zijplaat
        cube([breedte, plaat_dikte, plaat_hoogte]);
        // Schoren aan de buitenranden
        if (schoren) {
            schoor();
            translate([breedte - schoor_dikte, 0, 0]) schoor();
        }
    }

    // Twee knopgaten in de zijplaat
    for (s = [-1, 1])
        translate([breedte / 2 + s * knop_pitch / 2, -1, knop_z])
            rotate([-90, 0, 0])
                cylinder(h = plaat_dikte + 2, d = knop_D);

    // M4 heat insert gaten in de voet (doorlopend)
    for (s = [-1, 1])
        translate([breedte / 2 + s * insert_pitch / 2, insert_y, -1])
            cylinder(h = voet_dikte + 2, d = insert_D);
}
