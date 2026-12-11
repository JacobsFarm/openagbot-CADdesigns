# CAN-bus bedrading: hoofdstring

Eén bus, één rechte lijn: Jetson → 4× VESC → accu → Linak / overige CAN-onderdelen.
Kabel 20 AWG, 3 aders, Deutsch DTM 3-polig. Verplaatst vanuit `Bruut_OpenAgbot/VESC`. Schema's: [can_bus_bedrading.html](can_bus_bedrading.html), [can_connectors.svg](can_connectors.svg), [can_connectors_dtm.svg](can_connectors_dtm.svg).

## Pinout (op elke DTM hetzelfde)

> **Geel = CAN H = pin 2**
>
> **Groen = CAN L = pin 1**
>
> **Blauw = GND = pin 3**

| DTM-pin | Draadkleur | Signaal |
|---|---|---|
| **1** | 🟢 Groen | **CAN L** |
| **2** | 🟡 Geel | **CAN H** |
| **3** | 🔵 Blauw | CAN GND |

![DTM-pinout](can_connectors_dtm.svg)

- **Welke is pin 1?** De cijfers 1, 2 en 3 staan op het huis gegoten, naast de gaatjes aan de achterkant (draadkant). Volg die en tel niet zelf.
- Kijk je op de voorkant, dan staat pin 1 bij de male (DTM04-3P, met pinnen) links en bij de female (DTM06-3S, met gaatjes) rechts. Steek je ze in elkaar, dan komt pin 1 op pin 1.
- Let op: op de VESC (JST-GH) zijn de nummers anders: geel naar pin 2 en groen naar pin 3. Zie "Per apparaat".
- Geel = H en groen = L is de gangbare CAN-kleurcode (CiA 303-1, J1939). Blauw voor GND is geen standaard, houd het overal gelijk.
- Twist geel en groen samen (ongeveer 1 slag per 2 cm, dat hoeft niet exact) en leg blauw ernaast. Ontwind bij de connectoren zo kort mogelijk. Geen 5 V of accuplus op de bus.

## Volgorde en afstanden

1. Jetson (Innomaker USB2CAN, `can1`), 120 Ω aan op de print.
2. 20 cm kabel.
3. VESC 1, 2, 3, 4 (CAN ID 1 t/m 4).
4. Accu (BatteryLabs).
5. Linak / overige CAN-onderdelen.
6. Eindstekker met 120 Ω.

Geen sterpunten. Stub naar een apparaat maximaal 30 cm.

## Connectoren

| Plek | Connector |
|---|---|
| Hoofdlijn IN (kant Jetson) | male, DTM04-3P + wedge WM-3P |
| Hoofdlijn OUT (kant Linak) | female, DTM06-3S + wedge WM-3S |
| Tak naar apparaat, kant hoofdlijn | female DTM06-3S |
| VESC-pigtail | male DTM04-3P, 26 AWG naar de JST-GH |
| Eindstekker | male DTM04-3P, 120 Ω tussen pin 1 en 2 |

Contacten maat 20. Controleer de exacte artikelnummers bij de leverancier.

## Per apparaat

| Apparaat | Aansluiting | CAN L (groen) | CAN H (geel) | GND (blauw) |
|---|---|---|---|---|
| Innomaker USB2CAN | DB9 male | pin 2 | pin 7 | pin 3 |
| VESC | JST-GH 4-pin | pin 3 | pin 2 | pin 4 |
| Accu AS150U | datakabel | pin 3 | pin 2 | niet nodig |
| Linak / overig | datasheet | L | H | GND |

- **Pin 1 (5 V) van de Innomaker en van de VESC nooit aansluiten.**
- De accu heeft geen CAN GND-pin en geen terminatie. Pinnummers en aderkleuren van de datakabel zijn nog niet bevestigd door Battery Labs.
- Bij Linak: check baudrate en of het apparaat zelf termineert.

## Terminatie

- Alleen de twee uiteinden: Jetson-kant en de eindstekker achter het laatste apparaat.
- VESC's en accu termineren niet.
- Meten met alles uit: H–L ±60 Ω is goed, ±120 Ω is één kant mist, open is niets. H–GND en L–GND moeten hoogohmig zijn.

## Bouwregels

- CAN-kabel niet parallel naast fasekabels van de motoren of accuhoofdkabels; kruisen onder 90° is goed.
- Afscherming (indien gebruikt) aan één kant aan massa, aan de Jetson-kant.
- Trekontlasting op elke connector, wedgelock erin, ongebruikte kamers dichten.

## Baudrate

Accu staat standaard op 250 kbit/s, VESC's op 500 kbit/s. Op één bus moeten ze gelijk zijn. Plan is 250k voor alles: VESC Tool (alle 4), `CAN_BITRATE` in `start.sh` en `can_bitrate` in de config. Nog niet doorgevoerd.

## Eerste keer aanzetten

1. Doorgangstest per ader, Jetson tot einde.
2. H–L ±60 Ω, H–GND en L–GND hoogohmig.
3. Eerst één VESC, dan steeds één erbij, accu als laatste.
4. `candump can1` op de Jetson: je moet VESC-statusframes zien.
