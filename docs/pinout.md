# MIU spraudņa kontakti (pēc Saab WIS, 9-5 MY2005)

Avots: WIS "Control module, main instrument unit" (22 kontakti) un "Test readings, control module connections".
https://saabwisonline.com/9-5-9600/2005/3-electrical-system/main-instrument-unit/technical-data/test-readings-control-module-connections

Panelis vēl nav pārbaudīts ar multimetru. Pirms barošanas pārbaudīt vadu krāsas pret šo tabulu.

| Kontakts | Funkcija | Vada krāsa |
|---|---|---|
| 1 | +30 (akumulators, atmiņa) | RD |
| 2 | +15 (aizdedze, pamodina MIU) | RD/BU |
| 3 | aizmugurējā kreisā riteņa ātrums | VT |
| 4 | degvielas līmeņa devēja signāls (0,5–3,7 V) | YE/WH |
| 5 | nav savienojuma | |
| 6, 7, 11–15, 22 | lampu un brīdinājumu ieejas | |
| 8 | **I-bus +** → CAN-H | GN |
| 9 | P-bus - | WH |
| 10 | degvielas devēja masa | GY/WH |
| 16 | **I-bus -** → CAN-L | WH |
| 17 | P-bus + | GN |
| 18 | masa | BK |
| 19–21 | nav savienojuma | |

## Tīkls
- I-bus: CAN 2.0A (11 bitu ID), ātrā CAN fiziskais slānis, **47,619 kbit/s** (hobiju avoti: BlueSaab, ihitsov/Radio-Code-fix-SAAB-9-5).
- P-bus: ~10x ātrāks (WIS). Ar I-bus elektriski atdalīti, MIU ir vārteja starp tiem.
- Gala rezistori: WIS nav atrasts. Uz galda ieslēgt plates 120 Ω.

## Zināmie I-bus ID (hobiju kods, jāpārbauda)
- 0x337, 0x357: SID teksts; 0x368: SID teksta prioritāte; 0x348: audio teksta vadība
- 0x3C8: CD mainītāja sinhronizācija; 0x6A1 → 0x6A2: CD mainītāja pieprasījums/atbilde
- SID ir atsevišķs bloks (541), ne MIU daļa.

## Ko MIU saņem pa tīklu (WIS, bez ID)
- ECM: apgriezieni 0–7000, dzesēšanas temp. -40..215 °C, patēriņš, check engine, kruīzs, kvēlsveces (dīzelis)
- ESP: riteņu ātrumi RL/RR 0–300 km/h, ABS/ESP lampas (spidometru MIU rēķina pats)
- DICE: pagriezieni, aizmugurējais miglas lukturis; TWICE: durvis, stūres puse; SRS: gaisa spilvens; SID: apgaismojums

## Ligzdas skats (paneļa aizmugure, foto photos/01-ligzda.jpg)
Cipari ir iespiesti korpusā pie malējām tapām (22, 16, 15, 8, 7, 1), uz plates arī "22" un "16".
Numerācija skaitās no labās uz kreiso:

```
augšā  (7):  22  21  20  19 [18] 17 [16]
vidū   (8):  15  14  13  12  11 [10]  9 [ 8]
apakšā (7):   7   6   5 [ 4]  3 [ 2] [ 1]
```
[ ] = vajadzīgās: 1 +30, 2 +15, 18 masa, 8 CAN-H, 16 CAN-L, 4/10 degvielas devējs.
Uzmanīgi: 17 (P-bus +) ir starp 16 un 18, 9 (P-bus -) blakus 8.
