# Lēmumi un stāvoklis

## Mērķis (28.11.2026)
Saab 9-5 instrumentu panelis uz galda: atšifrēt I-bus ziņojumus un rādīt savus datus
(āra temperatūra no API, Claude nedēļas limits degvielas rādītājā u.c.).
Aizstāj ~/ford-mondeo-ipc (pauzēts: panelis guļ, pamošanās tikai pa CAN, CAN pāris nav apstiprināts).

## Panelis
- Saab 9-5 (9600), 2005, kreisā stūre, mehāniskā, apgriezienu skala līdz 6000 (droši vien dīzelis).
- Ražotāja kods 5373188, rrr.lt SKU BKZ8253. Nopirkts 28.11.2026, vēl nav saņemts.

## Kāpēc Saab
- WIS publiski: kontakti (docs/pinout.md), ko MIU saņem un no kā.
- MIU pamodina +15 vads (kont. 2), ne CAN ziņojums.
- Degvielas rādītājs: devēja signāls 0,5–3,7 V uz kont. 4 → var vadīt ar Arduino PWM+RC vai DAC, bez CAN.

## Aparatūra
Arduino Uno + MCP2515 plate (16 MHz). Plate pārbaudīta 28.11.: CANH/CANL = 2,5 V.
Sniffer ar 47,619 kbit/s (CNF1 0x07, CNF2 0xBF, CNF3 0x03; BRP 7, 21 TQ, paraugs 81 %). Kompilējas, nav pārbaudīts.

## Stāvoklis 28.11.2026 vakarā
Panelis uz galda, vadi: 1+2 +12 V, 18 masa, 10-18, 8/16 I-bus, 4 → D6 (degviela), 3 (riteņa ātrums) brīvs.
Strādā (sk. docs/findings.md): degviela (PWM uz 4 + aizdedzes cikls), spidometrs (frekvence uz 3, 980 Hz = 230 km/h),
apgaismojums un LCD spilgtums (0x410), pagriezieni un miglas lukturis (0x4A0), durvis (0x320).
Atšifrēts no MIU: 0x640 nobraukums, 0x460 ātrums, 0x630 degviela.
Nestrādā pa I-bus: temperatūra (0x5C0), gabarīti (0x3B0), spuldzes (0x320 b4).
Lodēt pie 9 un 17 nav vietas → vajag oriģinālo spraudni ar vadiem (P-bus: apgriezieni, temperatūra).

## Sākotnējais plāns (izpildīts)
1. Foto: priekša, uzlīme, spraudnis no abām pusēm.
2. Pārbaudīt vadu krāsas pret docs/pinout.md (1 RD, 2 RD/BU, 18 BK, 8 GN, 16 WH).
3. Masa 18 ↔ plates GND; CAN-H → 8, CAN-L → 16; 12 V uz 1 un 2 ar strāvas ierobežojumu 0,5 A.
4. `pio run -e sniffer -t upload`, `python tools/session.py COMx 4 1 n 60 s 2`.
