# Bedrading smart panel (2 VESC)

Schema: **[wiring.html](wiring.html)** (open in de browser; printbaar, met afvinklijst).

CAN-bus hoofdstring met DTM-connectoren: **[can/README.md](can/README.md)** en [can/can_bus_bedrading.html](can/can_bus_bedrading.html). Geel = CAN H = DTM pin 2, groen = CAN L = DTM pin 1, blauw = GND = pin 3.

Stand 5 december 2026. Dit is een **ontwerp** uit de documentatie, facturen en code. Het is niet nagemeten aan de robot.

## Opbouw in het kort

| Onderdeel | Keuze |
|---|---|
| Accu | BatteryLabs MBH3+, 14S 50 Ah, Nor-off BMS, AS150U (de EGO-accu is vervallen) |
| Aandrijving | 2× VESC Classic 100V, 2× Quinder 8" 48 V 550 W (achter) |
| Sturen | 2× HBS86H + NEMA 34 (voor), Arduino UNO R4 Minima |
| Computer | Jetson Orin Nano |
| Voeding elektronica | Mean Well DDR-120C-12 (33,6–67,2 V in, 12 V / 10 A, geïsoleerd) |
| Netwerk en data | Teltonika-router, Linovision PoE-switch, Waveshare USB-hub, Innomaker USB2CAN, simpleRTK 4 Dual (X20D) |

## Draadlijst

| Van | Naar | Draad | Via |
|---|---|---|---|
| Accu + | plusrail | 10 mm² | F0 60 A |
| Accu − | minrail | 10 mm² | |
| Plusrail | key (AS150U pin 1) | 0,5 mm² | F5 1 A, S1 |
| Plusrail | VESC 1 / VESC 2 | 4 mm² | F1 / F2 25 A |
| Plusrail | HBS86H #1 en #2 | 2,5 mm² | F3 15 A |
| Plusrail | DC-DC ingang | 1,5 mm² | F4 5 A traag |
| Minrail | VESC's, drivers, DC-DC ingang | als de plusdraad | |
| DC-DC uitgang | 12 V-zekeringblok | 2,5 mm² | |
| 12 V-blok | Jetson / router / PoE / USB-hub | 0,75–1,5 mm² | F11–F14: 5 / 2 / 7,5 / 2 A |
| USB2CAN DB9 7 / 2 / 3 | VESC 1 CAN pin 2 / 3 / 4 | getwist + GND | |
| VESC 1 CAN pin 2 / 3 / 4 | VESC 2 CAN pin 2 / 3 / 4 | getwist + GND | 120 Ω bij VESC 2 |
| Arduino D2 / D3 / D4 | links PUL+ / DIR+ / ENA+ | signaal | |
| Arduino D5 / D6 / D7 | rechts PUL+ / DIR+ / ENA+ | signaal | |
| Arduino GND | PUL−, DIR−, ENA− van beide drivers | signaal | |

Motor- en halldraden staan op blad 2. Draaddiktes gelden voor korte draden binnen het paneel.

## Rekensom stroom

| Verbruiker | Maximaal uit de accu |
|---|---|
| 2 VESC's (Battery Current Max 20 A) | 40 A |
| 2 stuurdrivers | schatting, ca. 10 A piek |
| DC-DC (120 W) | ca. 3–4 A |
| Totaal | ca. 54 A. Accu: 60 A continu, 100 A piek (3 s) |

Past bij 2 VESC's. Voor 4 VESC's moet de accustroom per VESC omlaag (ca. 12 A) en moeten F0 en de rails opnieuw bekeken worden.

## Planning

De volledige afvinklijst staat onderaan `wiring.html`.

| Fase | Wat | Klaar als |
|---|---|---|
| 0 | Open punten navragen, onderdelen bestellen | pinout bevestigd, onderdelen binnen |
| 1 | Paneel opbouwen, accu los | alles gemonteerd en gelabeld, geen sluiting |
| 2 | Accu en key | S1 zet de rails aan en uit |
| 3 | 12 V-zijde | Jetson start vanzelf, 12 V-min los van accu-min |
| 4 | VESC's en CAN | 60 Ω, beide VESC's op `candump can1` |
| 5 | Motoren, robot op bokken | hall-detectie goed, dodeman stopt de wielen |
| 6 | Sturen | beide wielen goed en genuld |
| 7 | Eindcontrole | proefrit zonder warme stekkers |

## Bestellijst (controleer wat je al hebt)

- 2e VESC Classic 100V (stond in het kostenoverzicht van 13-09 als "nog te bestellen")
- Mean Well DDR-120C-12
- Zekeringhouders en zekeringen ≥ 70 V DC: 60 A, 2× 25 A, 15 A, 5 A traag, 1 A
- 12 V-zekeringblok (4 groepen of meer)
- Verdeelrails of klemmen voor plus (afgeschermd) en min
- AS150U-M kabel met handle (Battery Labs SKU 43017 en 43019)
- Schakelaar S1 (vergrendelend)
- 120 Ω-weerstand voor VESC 2, JST-GH-kabels
- Later, voor het uitlezen van de accu: 2e geïsoleerde USB2CAN en 2× 120 Ω

## Open punten

1. Pinnummers en draadkleuren van de AS150U-datakabel (Battery Labs, +31 71 569 0514).
2. Staat de voorlading van de BMS aan, en kan die de condensatoren van 2 VESC's aan?
3. Voedingsbereik van de HBS86H: typeplaatje controleren (volle accu 58,8 V).
4. Ingangsbereik van de Waveshare USB-hub controleren voor je hem op 12 V zet.
5. PoE-budget bij 12 V en het aantal PoE-camera's.
6. Noodstop: een knop in de key-draad zet alles uit, ook de Jetson. Een rijdende noodstop (contactor met een pad voor remenergie) is niet ontworpen.
7. Verlichting zit niet in dit plan.
8. `panel.scad` heeft nog geen plek voor zekeringen, rails, DC-DC-omvormer, router en PoE-switch, en rekent met 4 drivers en 2 Arduino's.
9. De software leest de accu-CAN nog niet; accuspanning komt van de VESC's.

## Bronnen

- `Bruut_OpenAgbot`: `VESC/README_wiring.md`, `VESC/README_can.md`, `setup/information/steppermotor_information.json`, Arduino-firmware
- `F:\veldrobot\Onderdelen merken\Battery Labs` (datasheet DS6, CAN BSI Guide v2.4)
- Jetson-ingang 9–20 V: [NVIDIA-forum](https://forums.developer.nvidia.com/t/jetson-orin-nano-input-voltage/298625), nog niet in de officiële specificatie nagezien
