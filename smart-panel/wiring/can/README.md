# CAN-bus bedrading: hoofdstring

Eén bus, één rechte lijn: Jetson → 4× VESC → accu → Linak / overige CAN-onderdelen.
Kabel 20 AWG, 2 aders, Deutsch DT 2-polig. Verplaatst vanuit `Bruut_OpenAgbot/VESC`. Schema's: [can_bus_bedrading.html](can_bus_bedrading.html), [can_connectors.svg](can_connectors.svg), [can_connectors_dt.svg](can_connectors_dt.svg).

## Pinout (op elke DT hetzelfde)

> **Geel = CAN H = pin 2**
>
> **Groen = CAN L = pin 1**

| DT-pin | Draadkleur | Signaal |
|---|---|---|
| **1** | 🟢 Groen | **CAN L** |
| **2** | 🟡 Geel | **CAN H** |

![DT-pinout](can_connectors_dt.svg)

- **Welke is pin 1?** Volg het cijfer op het huis, tel niet zelf. Van voren gezien spiegelen male en female.
- Let op: op de VESC (JST-GH) zijn de nummers anders: geel naar pin 2 en groen naar pin 3.
- Twist geel en groen samen (ongeveer 1 slag per 2 cm). Geen 5 V of accuplus op de bus.
- **Massa van de Jetson-adapter:** losse draad van DB9 pin 3 naar VESC JST-GH pin 4, niet door de DT. De adapter is geïsoleerd; zonder die draad kun je willekeurige CAN-fouten krijgen.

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
| Hoofdlijn IN (kant Jetson) | male, DT04-2P + wedge W2P |
| Hoofdlijn OUT (kant Linak) | female, DT06-2S + wedge W2S |
| Tak naar apparaat, kant hoofdlijn | female DT06-2S |
| VESC-pigtail | male DT04-2P |
| Eindstekker | male DT04-2P, 120 Ω tussen pin 1 en 2 |

Contacten maat 16. Die zijn te groot voor de 26 AWG van de JST-GH: soldeer de dunne draad vlak bij de VESC aan. Controleer de artikelnummers bij de leverancier.

## Per apparaat

| Apparaat | Aansluiting | CAN L (groen) | CAN H (geel) |
|---|---|---|---|
| Innomaker USB2CAN | DB9 male | pin 2 | pin 7 |
| VESC | JST-GH 4-pin | pin 3 | pin 2 |
| Accu AS150U | datakabel | pin 3 (dun zwart) | pin 2 (dun rood) |
| Linak / overig | datasheet | L | H |

- **Pin 1 (5 V) van de Innomaker en van de VESC nooit aansluiten.**
- De accu heeft geen terminatie.
- Bij Linak: check baudrate en of het apparaat zelf termineert.

## Terminatie

- Alleen de twee uiteinden: Jetson-kant en de eindstekker achter het laatste apparaat.
- VESC's en accu termineren niet.
- Meten met alles uit: H–L ±60 Ω is goed, ±120 Ω is één kant mist, open is niets. H en L naar accu-min moeten hoogohmig zijn.

## Bouwregels

- CAN-kabel niet parallel naast fasekabels van de motoren of accuhoofdkabels; kruisen onder 90° is goed.
- Afscherming (indien gebruikt) aan één kant aan massa, aan de Jetson-kant.
- Trekontlasting op elke connector, wedgelock erin, ongebruikte kamers dichten.

## Baudrate

Accu staat standaard op 250 kbit/s, VESC's op 500 kbit/s. Op één bus moeten ze gelijk zijn. Plan is 250k voor alles: VESC Tool (alle 4), `CAN_BITRATE` in `start.sh` en `can_bitrate` in de config. Nog niet doorgevoerd.

## Eerste keer aanzetten

1. Doorgangstest per ader, Jetson tot einde.
2. H–L ±60 Ω, H en L naar accu-min hoogohmig.
3. Eerst één VESC, dan steeds één erbij, accu als laatste.
4. `candump can1` op de Jetson: je moet VESC-statusframes zien.
