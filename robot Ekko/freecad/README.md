# Ekko OpenAgbot - FreeCAD model

De grote variant van Bruut: Quinder 16" 60V hubmotoren met 200/70R16-banden, koker 60 x 60 x 3 en een langere
wielbasis. Spoorbreedte, stuurmotoren, lagers, schakelkasten en kastpootjes zijn gelijk aan Bruut.

![achteraanzicht](previews/1_robot_rear_right.png)
![stuurkop](previews/3_front_steering_unit.png)

**De maten van de hubmotor zijn geschat uit foto's. Meet de motor na voordat er iets gesneden wordt**
(zie [Nameten](#nameten)).

![wiel](wheel/quinder_16inch_wiel.png)

## Hoofdmaten

| | Bruut | Ekko |
| --- | --- | --- |
| spoorbreedte (hart-hart wielen) | 1050 | 1050 |
| wielbasis | 1000 | **1400** |
| band | 430 x 100 | **686 x 198** (200/70R16 Galaxy Garden Pro R-3+) |
| ashoogte | 215 | **343** |
| koker | 40 x 40 x 2 | **60 x 60 x 3** |
| balklengte onder / boven | 1500 / 1300 | 1500 / **1800** |

Ekko buitenmaat in het model: ca. 1560 x 2100 x 1670 mm (b x l x h, met antennes en kasten).

## Gelijk aan Bruut

- Per voorwiel: NEMA34-stappenmotor, PX86 5:1, klauwkoppeling D45 L66, 2x UCFL207, voetplaat
  `plate_feet_stepper_motor`, inductiesensor LJ8A3.
- 2x VEVOR-kast 60x60x20 en 4x `cabinet_leg`, met dezelfde 4 gaten per pootje in de kastbodem.
- 2x ArduSimple-antenne met 5/8-lasadapter.
- Gatenraster 50 mm, M10 (10,4).

## Speciaal voor Ekko

| Onderdeel | Aantal | Maat | Verschil met Bruut |
| --- | --- | --- | --- |
| `bracket_top_plate` | 4 | 340 x 300 x 5, gaten 100 x 200 | groter, 5 mm |
| `bracket_side_plate` | 8 | 493 hoog, 300 breed, 5 dik | groter, assleuf 19 mm |
| `axle_bracket` | 8 | 150 x 64 x **8**, boutgaten op 55 uit het hart | dikker vanwege het koppel |
| vulbus om de as | 8 | O40 / O24,2 x 52 | nieuw |
| `plate_stepper_motor` | 6 | 260 x 160 x 5 | 70 langer |
| `stepper_motor_axle` (kingpin) | 2 | O35-deel 172 lang | 20 langer |
| houten blok achter | 2 | 140 x 260 x 55 | 70 langer |
| `induction_sensor_plate` | 2 | volgt de grotere top plate, onderbeen 100 omlaag | ander model |
| onderste balk | 4 | 60 x 60 x 3 x 1500, zelfde gatenpatroon | dikker |
| bovenste balk | 4 | 60 x 60 x 3 x 1800 | dikker en langer, ander gatenpatroon |
| antennebout en afstandskoker | 2 | M10 x **140**, koker 40 x 40 x 2 x **60** | langer |

Bovenste balk, gaten gemeten uit het midden van de balk, naar beide kanten: 275, 325 en 375 (pootjes van de kast) en
400 t/m 850 om de 50 (wielunits). Door het grotere top-plate-patroon (200) vallen de wielgaten niet meer op het
raster van de kastpootjes, vandaar de twee rijen.

## Nameten

Er is geen maattekening van de 60V-motor. De handleiding geeft alleen de elektrische gegevens. Bekend zijn de band
(686 x 198, datablad) en de velgmaat 16". De rest staat in `agbot_params.py` en is geschat uit foto's:

| Parameter | Waarde | Wat |
| --- | --- | --- |
| `axle_dia` / `bolt_dia` | 19 / 24,2 | platte kant en ronde deel van de as (M24, SW36) |
| `hub_cover_dia` / `hub_cover_width` | 300 / 130 | motorhuis: deksel en breedte |
| `hub_flange_holes` / `hub_flange_height` | 90 x 80 / 25 | kruisflens met 4 x M10 |
| `rim_width` / `rim_flange_dia` | 152 / 440 | velg |

**Controleer ook of de motor aan beide kanten een as heeft.** Het model gaat daarvan uit, net als bij Bruut. De foto's
laten alleen de kabelkant zien. Bij een enkelzijdige as past deze vork niet.

`hub_width` (250, binnenmaat van de vork) is een eigen keuze: 26 mm ruimte naast de band.

## Niet berekend

- **Koppel op de as.** De handleiding noemt 900 Nm lock-in torque. De asplaten zijn daarom 8 mm, maar de sterkte van
  asplaat, zijplaat en as-plat is niet doorgerekend. De kruisflens op het motorhuis is niet gebruikt.
- **Stuurkoppel.** Dezelfde NEMA34 (12 Nm) met 5:1 geeft hooguit 60 Nm. Een grove schatting voor stilstaand sturen
  met ruim 100 kg per wiel is 45 tot 70 Nm. Dat kan te krap zijn.

## Software

Voor `data/config.json`: wielbasis 1,40 m, spoor 1,05 m, `antenna_offset_forward_m` 0.1,
`antenna_offset_right_m` 0.725, `heading_offset_deg` 0. Na te meten op de robot.

## Bestanden en gebruik

| Bestand | Inhoud |
| --- | --- |
| `Ekko_OpenAgbot.FCStd` | het model, gegenereerd, niet met de hand aanpassen |
| `agbot_params.py` | alle maten; regels met `EKKO` wijken af van Bruut |
| `agbot_parts.py`, `build_agbot.py` | onderdelen en opbouw |
| `run_in_freecad.py` | open in FreeCAD 1.1 en voer uit (F6) om opnieuw te genereren |
| `wheel/quinder_16inch_wiel.FCStd` | los model van het 16" wiel: band, velg, motorhuis, as en kabel |
| `export_wheel.py` | maakt `wheel/` opnieuw, plus een kopie en STL's in `F:\veldrobot\3d print files\Quinder 16 inch wiel` |
| `animate_agbot.py`, `make_gif.py` | animatie, zoals bij Bruut |

Het antennemodel (STEP) en het kastscript komen uit `robot Bruut/openscad/imports` en `smart-panel/`.
Controle: geen overlap tussen de onderdelen bij rechtuit, 35/25 en -25/-35 graden (op de schroefdraad in de antenne
en de kabel in de as na).

Er zijn nog geen OpenSCAD- of DXF-bestanden voor Ekko.
