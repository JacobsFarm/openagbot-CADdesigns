# Bruut OpenAgbot - FreeCAD model

FreeCAD 1.1 versie van het ontwerp: 2 vaste hubmotorwielen achter, 2 sturende hubmotorwielen voor met elk een
stappenmotor (NEMA34 + 5:1 planeetkast) erboven. Gebouwd uit de OpenSCAD-bestanden, de foto's in `docs/images/`
en de maten van de gekochte onderdelen (links in `openscad/imports/README.md`).

![achteraanzicht](previews/1_robot_rear_right.png)
![stuurkop](previews/3_front_steering_unit.png)

## Bestanden

| Bestand | Inhoud |
| --- | --- |
| `Bruut_OpenAgbot.FCStd` | het model (openen in FreeCAD) |
| `agbot_params.py` | alle maten, zelfde namen en waarden als `config/parameters.scad`, plus de nieuwe stuurparameters |
| `agbot_parts.py` | een functie per fysiek onderdeel (zoals `parts/*.scad`) |
| `agbot_stickers.py` | ontwerp van de stickers (tekst, kleur, maat, plek), aan/uit |
| `build_agbot.py` | zet de onderdelen in de boomstructuur, kleurt ze en slaat op |
| `run_in_freecad.py` | start-macro: open in FreeCAD en voer uit (F6), dan wordt het model opnieuw gegenereerd |
| `animate_agbot.py` | animatie rijden en draaien: kinematica, live afspelen in FreeCAD, frames renderen |
| `make_gif.py` | zet de gerenderde frames om naar een GIF (Pillow) |
| `previews/` | afbeeldingen (isometrisch, bovenaanzicht, zijaanzicht, achteraanzicht, stuurkop) en `animation_drive_turn.gif` |

Opnieuw genereren overschrijft het open document `Bruut_OpenAgbot` en `Bruut_OpenAgbot.FCStd`.
Pas maten aan in `agbot_params.py`, nooit in het FCStd-bestand zelf (die onderdelen zijn niet parametrisch).

## Assen

x = rechts, y = rijrichting (voor = +y), z = omhoog, grond = z 0. Wielmiddens op x = ±525, y = ±500, as op z = 215.
In FreeCAD's "Front"-weergave kijk je dus naar de achterkant van de robot; "Rear" toont de voorkant.

## Boomstructuur

```
Bruut_OpenAgbot_robot
  chassis_frame                  4 onderste balken (chassis_beam_1), 4 bovenste balken (chassis_beam_2), 2 GNSS-antennes
  wheel_unit_rear_left / right   hubmotorwiel, wielbeugel, houten blok, boutwerk
  wheel_unit_front_left / right  stuurkop: 3 platen, 2 flenslagers, planeetkast, stappenmotor, draadstangen
    steered_part_front_*         alles dat meedraait met het stuur: wiel, beugel, voetplaat, kingpin, koppeling
  cabinet_left / right           schakelkast VEVOR 60x60x20 op 2 pootjes, deur naar buiten (vevor_door_* draait apart)
  optional_frame_cover_NOT_ON_PHOTOS   main_base_plate, upright_wall, protection_cover (verborgen)
```

## Stuurkop

Van boven naar beneden: NEMA34 motor, PX86 planeetkast, motorplaat, klauwkoppeling, bovenste lager, plaat op de
onderste balken, plaat onder de onderste balken, onderste lager, voetplaat, top plate van de wielbeugel. De drie platen
zijn allemaal `plate_stepper_motor`; vier draadstangen M10 lopen door de platen en de balken.

De bovenste balken liggen 150 mm links en rechts van het wielhart, met de stuurkop ertussen.

## Schakelkasten

![kasten](previews/7_cabinets.png)
![pootje](previews/8_cabinet_leg.png)
![kastbodem](previews/9_cabinet_floor.png)
![onderkant met bodemplaat los](previews/10_cabinet_underside.png)

Links en rechts staat een VEVOR-kast (`smart-panel/panel/parts/VEVOR IP kast 60x60x20`) in de lengte midden op de
robot, 100 mm boven de bovenste balken zodat de kabels er van onderen in kunnen. Elke kast staat op twee gelijke pootjes
(`cabinet_leg`): een strip van 579 x 120 x 4 mm met vier zettingen.

- Voeten: 4 gleufgaten per voet, 25 mm uit elkaar, zodat er altijd twee op de balkgaten (steek 50 mm) vallen.
  Hart-op-hart van de balken mag 250 tot 350 mm zijn (nu 300). De bouten gaan door de bestaande balkgaten op y = 275 en 325.
- Bovenkant: twee lange sleuven. In de kastbodem komen 4 gaten van 10,4 mm per pootje, zelf te boren:
  247,5 en 282,5 mm uit het midden van de kast, 44 en 134 mm van de rug.
- De losse bodemplaat (445 x 150 mm) valt van onderen in een verdiepte rand. De pootjes blijven er 5 mm naast, zodat
  de plaat er met de kast op de robot uit kan.
- Het pootje steekt 47,5 mm buiten de kast uit, daar zit de tweede balkbout.

Deuren openen: `build_agbot.set_cabinet_doors(100, 100)`.

## Stickers

![stickers](previews/11_stickers.png)

Op beide kastdeuren staat bovenin "OpenAgbot Bruut" in Bebas Kai: OpenAgbot zwart, Bruut emerald green (`#50C878`),
440 mm breed. Het ontwerp staat alleen in `agbot_stickers.py`; na een wijziging `run_in_freecad.py` draaien, dan
worden het model en het snijbestand op ware grootte (`stickers/openagbot_bruut.svg`) bijgewerkt.

- Alle stickers weg: `SHOW = False`. Een enkele: `"on": False`. Daarna opnieuw bouwen.
- Even verbergen zonder te bouwen: `import agbot_stickers; agbot_stickers.set_visible(False)`.
- Extra sticker: een blok toevoegen aan `STICKERS`.

Het lettertype `BebasKai.ttf` moet in Windows geinstalleerd zijn, anders wordt het model zonder stickers gebouwd.

## GNSS-antennes

Twee ArduSimple Budget Survey Tripleband antennes (AS-ANT3B-BUDSUR) op de linker uiteinden van de voorste en de
achterste dwarsbalk (x = -725, y = -575 en +575), 1150 mm hart op hart, in de rijrichting. Achter is master (GPS1),
voor is slave (GPS2). De TNC-connector wijst langs de robot naar het midden. Het STEP-model staat niet in git,
download: zie `../openscad/imports/README.md`.

Van boven naar beneden:

| Onderdeel | Maat |
| --- | --- |
| Draad in de antenne | 5/8"-11 TPI (UNC): 15,875 mm, spoed 2,309 mm, lengte in het model 16 mm |
| Kop 5/8 bout | sleutelwijdte 15/16" (23,8 mm), hoogte 9,9 mm |
| Las | kop op kop |
| M10 bout, op zijn kop | M10 x 100 (spoed 1,5 mm), kop SW17, hoogte 6,4 mm |
| Afstandsstuk | stukje koker 40 x 40 x 2, 40 mm lang, anders raakt de antenne de bovenbalk |
| Onder de dwarsbalk | sluitring 20 x 2 en moer M10 |

De draad is in het model een gladde cilinder.

Voor de software (`data/config.json`, blok `gnss`), berekend uit het model en op de robot na te meten:
`heading_offset_deg` 0, `antenna_offset_forward_m` 0.075, `antenna_offset_right_m` 0.725 (midden achteras gezien
vanaf de master-antenne).

## Inductiesensoren

Op beide voorwielen een LJ8A3-2-Z/AX (M8, NPN NC, 2 mm) op de Z-beugel uit `induction_sensor_plate.scad`. Het
bovenbeen ligt op de bovenste lagerplaat onder de moeren van de twee voorste draadeinden M10. Bij rechtuit zit de
sensor boven de linker voorhoek van de top plate, 2 mm erboven; bij sturen draait de plaat eronder weg.

Het sensorgat is 8,5 mm, gelijk aan de `.scad` (stalen versie; `induction_sensor_plate_print.scad` is de
3D-printversie). De sensor is een eenvoudig model (M8 x 45, moeren SW13), niet nagemeten.

## Sturen

Draai `steered_part_front_left` / `steered_part_front_right` (Placement, rotatie om z; + = naar links), of in de
Python-console:

```python
import build_agbot
build_agbot.set_steering(30, 22)
```

Binnenwiel scherper dan buitenwiel (Ackermann), zie ook `setup/information/steppermotor_information.json`.

## Animatie

![rijden en draaien](previews/animation_drive_turn.gif)

De robot rijdt 1,2 m rechtuit (0 naar 1 m/s), stuurt naar links, draait 90° en rijdt weer rechtuit tot stilstand.
Kinematica: fietsmodel op het midden van de achteras. Elk voorwiel krijgt zijn eigen stuurhoek (Ackermann: bij 25°
middenhoek staat het binnenwiel op 31,7° en het buitenwiel op 20,5°, draaicirkel 2,1 m), alle wielen rollen zonder
slip af en de stuurmotoren draaien met 35°/s. Snelheid, hoeken en afstanden staan bovenaan `animate_agbot.py`.

Live afspelen in FreeCAD (het model `Bruut_OpenAgbot` moet open staan, de camera volgt de robot):

```python
import animate_agbot
animate_agbot.play()
animate_agbot.stop()
```

De GIF opnieuw maken (frames renderen in FreeCAD, daarna in een gewone terminal):

```python
animate_agbot.render_all(r"C:\temp\frames")
```

```
python make_gif.py C:\temp\frames previews\animation_drive_turn.gif 15
```

## Wat komt waar vandaan

**Exact uit OpenSCAD** (volume en afmetingen vergeleken met een OpenSCAD-STL-export: verschil < 0,01 %):
`bracket_top_plate`, `bracket_side_plate` (gebogen uitvoering), `axle_bracket`, `chassis_beam_1`, `chassis_beam_2`,
`main_base_plate`, `upright_wall`, `protection_cover`, positie van de wielen.
Ook `plate_stepper_motor`, `plate_feet_stepper_motor` en `stepper_motor_axle` (verschil < 0,1 %, door de afronding van
de STL).

**Maten uit de STEP-modellen, vereenvoudigd nagebouwd:** flenslager UCFL207, planeetkast PX86 (as 16 mm, zonder spie
getekend) en klauwkoppeling D45 L66 (16 x 20 mm, spiebanen 5 mm; de binnenmaten zijn geschat).

**Afgeleid uit de foto's of geschat (aanpassen in `agbot_params.py`):**
- `upper_beam_offset_x` = 150 mm, gemeten op `bruut_workshop_front`;
- `steering_gap` = 55 mm tussen top plate en onderste balken; achter vult een houten blok die ruimte. Het onderste
  lager blijft daarmee maar 0,6 mm boven de voetplaat;
- `motor_len` = 172 mm (van een 34HS59), top van de motor op 1061 mm;
- lengte van de draadstangen;
- hoogte van de 5/8 en M10 boutkoppen volgens de norm, niet nagemeten.

**Vervangers** (de STL's `hubmotor_quinder*.stl` en `tire_4.8_4.00-8.stl` staan niet in de repo): band 430 x 100 met
tractorprofiel, velg 8", motorhuis O160 x 140. Alle vier de wielen zijn gelijk, ook de voorste (op de foto's zitten
daar nog andere banden).

**Niet gemodelleerd:** kabels, trekhaak, label op de motor, afschuiningen op moeren.

## Aandachtspunten

- De optionele frame-onderdelen (uit `chassis_frame_asm.scad`) staan niet op de foto's en botsen met de rechter
  stuurkop (stappenmotor op x = 525, y = 500). Daarom verborgen.
- In OpenSCAD liggen de onderste balken 2 mm boven de top plate (`bracket_top_z` als plaatmidden). Hier liggen ze
  tegen de plaat of het houten blok.
- De optionele `main_base_plate` heeft zijn gaten op 50 mm van het wielhart. De bovenste balken liggen nu op 150 mm, dus
  die plaat past zo niet meer op de balken.
- Spoorbreedte 1050 mm en wielbasis 1000 mm zijn nagemeten op `bruut_workshop_front` (1047 en 995 mm).
- Controle op interferentie: geen overlap tussen de 126 zichtbare onderdelen, rechtuit en bij stuurhoeken van 35/25 en
  -35/-25 graden.
