# Atradumi

## 28.11.2026: pirmā saruna I-bus (47,619 kbit/s), tapas 8/16
Barošana 12 V uz 1+2, masa 18. Žurnāli: logs/20261128-215905.log (bez ACK), nākamais (ar ACK).

- Bez ACK (klausīšanās režīms): MIU atkārto vienu kadru `0x6AA BA 00 FF 93 81 0A 40 00` ik pēc ~3,5 ms (neviens neapstiprina).
- Ar ACK (normal) MIU sūta 5 ID:

| ID | Biežums (aptuveni) | Piemērs | Hipotēze |
|---|---|---|---|
| 0x6AA | ~10 ms, 1. baits cikliski xA (x = 0,1,2,6,8,9,B,D,E) | `DA 00 04 22 80 00 00 00` | multipleksēts statuss / tīkla pārvaldība; xB varianti `BA ..` nes citus datus |
| 0x620 | ~80 ms | `00 00 00 F5 B4 B0 00 00` | ? (imobilaizera ID uz TWICE? WIS: MIU sūta imob. ID) |
| 0x460 | ~80 ms | `33 00 00 00 00 00 7F FF` | **ātrums/apgriezieni**: 9-3 I-bus decoders (pikkupossu) 0x460 b1-2 = apgr., b3-4 = ātrums x10. Ātrumu WIS saka MIU sūta citiem |
| 0x630 | ~1 s | `0F 00 00 00 00 00 00 00` | ? (degvielas līmenis? WIS: MIU sūta uz SID/ECM) |
| 0x640 | ~1 s | `00 01 3E 31 6C 00 00 00` | **APSTIPRINĀTS: nobraukums.** b1..b4 big-endian = 0x013E316C = 20 853 100 → /100 = 208 531 km (displejā 208531). Vienība 10 m |

## Degvielas devēja ieeja (4. tapa, 10 ↔ 18), atkārtojams
| 4. tapa | 0x460 b0 | 0x630 b0 | Rādītājs |
|---|---|---|---|
| atvienota | 33 | 0F | tukšs, tukšās bākas lampa |
| 3,3 V (Arduino) | 03 | 03 | nekustas |
Hipotēze: 0x630 b0 0F = devēja kļūda (pārrauts), 03 = derīgs signāls; 0x460 b0 augšējais nibls 3 = brīdinājums.
3,3 V varbūt nozīmē "tukšs" (augstāks spriegums = tukšāks?). Jāmēģina ~1-1,5 V.

## Spidometrs no riteņa ātruma ieejas (3. tapa), 28.11.2026
Nejauši D6 PWM (980 Hz, Arduino analogWrite uz D6) nonāca uz 3. tapas (RL riteņa ātrums), ne 4.
- Spidometrs rāda **230 km/h** pie 980 Hz → ~4,26 Hz uz km/h (linearitāte vēl jāpārbauda). Impulsu platums neietekmē.
- **0x460 b3..b4 = ātrums x10**: `33 00 00 08 FF 00 7F FF` → 0x08FF = 2303 → 230,3 km/h. APSTIPRINĀTS (sakrīt ar pikkupossu 9-3).
- **0x640 nobraukums aug**: ~6,3 vienības/s = 63 m/s ≈ 230 km/h. Panelis skaita nobraukumu no riteņa ieejas, un tas glabājas panelī (≈ +8 km šajā testā).
- 0x630 palika 0F → 4. tapa šajā testā nebija pievienota.

## Degviela strādā (4. tapa, D6 PWM 980 Hz), 28.11.2026, logs/20261128-223034.log
0x630 nes degvielas datus:
| Spriegums | 0x630 b5..b6 (16 bit) |
|---|---|
| 0,5 V | 0x0004..0x0020 (~15) |
| 1,0 V | 0x0089..0x00A9 (~160) |
| 2,0 V | 0x01BE → 0x01E4 → 0x01EF (aug, filtrs) |
- b5..b6 = filtrēts devēja nolasījums, aug ar spriegumu. Hipotēze: ~ (U - 0,5 V) x 310, t.i. 0,1 % vienības (3,7 V ≈ 1000 = pilns).
- b3..b4 = **rādītā vērtība** (stipri slāpēta). Pēc aizdedzes (+15) izslēgšanas/ieslēgšanas pie 2,0 V: b3..b4 = 0x009F = 159, rādītājs uz **1/4**.
  Tad pie 0,5 V b3..b4 krīt ļoti lēni (9F → 9A ~35 s). Bez aizdedzes cikla rādītājs praktiski nekustas.
- Ātrais nolasījums notiek, ieslēdzot aizdedzi.
- **3,7 V + aizdedzes cikls → rādītājs PILNS** (apstiprināts 28.11.). 2,0 V → 1/4 (159). Tukšs ≈ 0,5 V.
- b0: 0F = devējs atvienots, 0C/03/00 = dažādi stāvokļi (aizdedzes brīdī 03).
- PWM bez RC filtra der (nolasījums ±10-20).

## Avoti
- https://pikkupossu.1g.fi/tomi/projects/i-bus/i-bus.html (9-3 I-bus, 0x460)
- https://github.com/kveilands/BlueSaab/blob/master/SaabCan.h (0x290 stūres pogas, 0x6A1 IHU statuss)

## MIU saņem pa I-bus (sūtām paši, komanda T)
- **0x410 apgaismojums: STRĀDĀ** (28.11.). `80 46 00 18 00 ..` = tumšs, `80 FD 00 18 00 ..` = gaišs. b1..b2 = DIMM 0x4600..0xFD00 (Liljemark).
- Pilns I-bus apraksts: docs/ref-ibus-liljemark.txt (Tomi Liljemark, 9-3 I-bus; arhīva kopija).
- **0x4A0 b2 bit0 = aizmugurējais miglas lukturis: STRĀDĀ.** b2 = 04 (LEFT) un 02 (RIGHT) pēc Liljemark neko neiededz.
- **0x4A0 b2 bit5 (0x20) = LABAIS pagrieziens, bit6 (0x40) = KREISAIS** (apstiprināts pa vienam, 28.11.). Biti 1..4 un 7 neko neiededz. Atšķiras no Liljemark 9-3 apraksta.
- **0x410 b3..b4 = gaismas sensors**: 0x1800 = tumšs (odometra LCD blāvs), 0x2C00 = gaišs (LCD spilgts). b1..b2 regulē bultas/skalas atsevišķi.
- **0x320 b1 = durvis: STRĀDĀ.** `80 7C ..` → panelis rāda visas durvis + bagāžnieku atvērtus. Pēc Liljemark: bit6 FL, bit5 FR, bit4 RL, bit3 RR, bit2 TRUNK, bit7 LOCKED (atsevišķi biti vēl jāpārbauda).
- 0x5C0 (dzesēšanas temp. 90 °C) pa I-bus: rādītājs nekustas → temperatūra nāk pa P-bus.
- **Spidometrs, kalibrēts (D5 tone → 3. tapa):** 213 Hz → 0x460 = 50,5; 426 Hz → 101,0; 639 Hz → 151,2 km/h. Lineārs, **4,22 Hz uz km/h**. Komanda `K<kmh>`.
- Bulta pēc 15 s turēšanas (ar 4,22 Hz/km/h): 50 → 52, 100 → 102, 150 → 152. Pastāvīgi +2 km/h (spidometri ar nolūku rāda nedaudz vairāk). Iepriekšējā 'dažāda kļūda' = bulta nepaspēja nostāties 6 s laikā.
- Korekcija ieslēgta: K<kmh> sūta kmh-2, lai bulta rāda precīzi (K100 → MIU 0x03D0 = 97,6 km/h, bulta ~100).
