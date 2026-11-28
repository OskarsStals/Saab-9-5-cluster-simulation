# Findings

Cluster: Saab 9-5 (9600) main instrument unit (MIU), part number 5373188, MY2005, LHD, manual, diesel scale.
Bench: Arduino Uno + MCP2515 CAN shield (16 MHz), I-bus at 47.619 kbit/s on MIU pins 8 (CAN-H) / 16 (CAN-L).
Power: 12 V on pins 1 (+30) and 2 (+15), ground on pin 18. All dates 2026-11-28. Raw captures in `logs/`.

Status legend: **confirmed** = checked on the bench against the gauge or display; *hypothesis* = not verified yet.

## 1. First contact

- In listen-only mode (no ACK) the MIU repeats a single frame `0x6AA BA 00 FF 93 81 0A 40 00` every ~3.5 ms, because nobody acknowledges it.
- As soon as the shield acknowledges frames (normal mode), the MIU starts sending five IDs:

| ID | Period (approx.) | Example | Meaning |
|---|---|---|---|
| 0x6AA | ~10 ms, byte 0 cycles through xA (x = 0,1,2,6,8,9,B,D,E), ~140 ms per variant | `DA 00 04 22 80 00 00 00` | *node status / network management* (like 0x6A1 head unit, 0x6A2 CD changer) |
| 0x620 | ~80 ms | `00 00 00 F5 B4 B0 00 00` | *unknown; possibly the immobilizer ID that WIS says the MIU sends to TWICE* |
| 0x460 | ~80 ms | `33 00 00 00 00 00 7F FF` | **confirmed: vehicle speed** in bytes 3..4 (see 3) |
| 0x630 | ~1 s | `0F 00 00 00 00 00 00 00` | **confirmed: fuel** (see 4) |
| 0x640 | ~1 s | `00 01 3E 31 6C 00 00 00` | **confirmed: odometer** (see 2) |

## 2. Odometer, 0x640 (confirmed)

Bytes 1..4 big-endian, unit 10 m: `00 [01 3E 31 6C] 00 00 00` = 0x013E316C = 20 853 100 → 208 531 km, same as the LCD.
Note: Liljemark's 9-3 description uses a 24-bit value in bytes 2..4. On this 9-5 the value needs byte 1 as well.

The odometer counts from the wheel-speed input and is stored in the cluster. Every speed test adds real kilometres to it.

## 3. Speedometer from the wheel-speed input, pin 3 (confirmed)

Pin 3 is the rear-left wheel-speed input (WIS). A 5 V square wave from the Arduino drives the speedometer directly, no CAN needed.

- Found by accident: 980 Hz PWM (analogWrite on D6) landed on pin 3 → speedometer 230 km/h. Duty cycle does not matter, only frequency.
- **0x460 bytes 3..4 = speed × 10**: `33 00 00 08 FF 00 7F FF` → 0x08FF = 2303 → 230.3 km/h (matches Liljemark's 9-3 layout).
- Calibration with `tone()` on D5:

| Frequency | MIU reports (0x460) |
|---|---|
| 213 Hz | 50.5 km/h |
| 426 Hz | 101.0 km/h |
| 639 Hz | 151.2 km/h |

  Linear: **4.22 Hz per km/h**.
- The needle (after holding 15 s) reads a constant **+2 km/h** above the MIU value: 50 → 52, 100 → 102, 150 → 152. At 0 it rests at about −1 (stop pin).
  Speedometers over-read on purpose. The `K<kmh>` command sends 2 km/h less so the needle shows the requested value (K100 → MIU 97.6 km/h, needle 100).
- The needle is damped: give it ~10–15 s to settle.

## 4. Fuel gauge from the sender input, pin 4 (confirmed)

WIS: fuel level sender signal on pin 4 (0.5–3.7 V), sender ground on pin 10. On the bench: pin 10 tied to ground (18), pin 4 driven by Arduino D6 PWM (980 Hz, no RC filter needed).

| Pin 4 | 0x630 byte 0 | 0x630 bytes 5..6 (TANK, raw) | Gauge |
|---|---|---|---|
| open | 0F | 0 | empty, low-fuel lamp |
| 0.5 V | 0C | ~0x0004..0x0020 (~15) | |
| 1.0 V | 0C | ~0x0089..0x00A9 (~160) | |
| 2.0 V | 0C | 0x01BE → 0x01EF (rising, filtered) | 1/4 after ignition cycle (AVGTANK 0x009F) |
| 3.7 V | | | **full** after ignition cycle |

- Layout matches Liljemark's 0x630: byte 0 VALID flags, bytes 1..2 fuel used since start (ml), **bytes 3..4 AVGTANK (shown value, heavily damped)**, **bytes 5..6 TANK (raw reading)**.
- Higher voltage = more fuel. 0.5 V ≈ empty, 3.7 V = full.
- The shown value is damped so strongly that it barely moves (9F → 9A in ~35 s). **A fast reading is taken when +15 (pin 2) is switched off and on.** So: set the voltage, then cycle ignition.
- Byte 0: 0F = sender open circuit; 0C / 03 / 00 seen in other states (03 right after ignition on).
- 0x460 byte 0 also changes with the sender (33 open, 03 with a valid signal): *probably warning flags*.

## 5. Messages the MIU accepts on the I-bus (sent from the Arduino with `T`, every 100 ms)

| ID | Data | Result |
|---|---|---|
| 0x410 | `80 46 00 18 00 00 00 00` / `80 FD 00 18 00 00 00 00` | **confirmed: gauge backlight** dim / bright. Bytes 1..2 = dimmer 0x4600..0xFD00 |
| 0x410 | bytes 3..4 = `18 00` / `2C 00` | **confirmed: light sensor** dark / bright → odometer LCD dim / bright (separate from the needles) |
| 0x4A0 | byte 2 bit 0 (`80 00 01 ..`) | **confirmed: rear fog lamp** |
| 0x4A0 | byte 2 bit 5 (`80 00 20 ..`) | **confirmed: RIGHT turn indicator** |
| 0x4A0 | byte 2 bit 6 (`80 00 40 ..`) | **confirmed: LEFT turn indicator** |
| 0x4A0 | byte 2 bits 1–4, 7 | nothing (Liljemark's 9-3 LEFT/RIGHT bits 2/1 do not apply here) |
| 0x320 | `80 7C 00 00 00 00 00 00` | **confirmed: all doors + trunk shown open**. Byte 1, **single bits confirmed**: bit 6 front left (driver, LHD), bit 5 front right, bit 4 rear left, bit 3 rear right, bit 2 trunk (bit 7 locked per Liljemark, not tested) |
| 0x310 | byte 1 bit 7 (`00 80 00 00 00 00 00 00`) | **confirmed: info display (SID) warning lamp**. Latches: stays on after the frame stops, cleared only by an ignition (+15) cycle. Not in Liljemark's 9-3 list; found with a block sweep (see 7) |
| 0x320 | byte 4 = 40 (bulb) | nothing |
| 0x3B0 | `80 76 74 B8 ..` (park lights) | nothing |
| 0x5C0 | `00 82 03 F9 ..` (coolant 90 °C) | nothing: coolant and rpm come from the ECM on the P-bus |

The cluster keeps the last 0x410 value after you stop sending it.

## 7. Block sweep method

Sending every ID 0x000-0x7FF with data `FF FF FF FF FF FF FF FF` (command `B`, IDs the MIU sends itself are skipped) and watching the cluster:

- 4 blocks of 0x200 IDs: only block 0x200-0x3FF lit something new (info display lamp, plus the known doors from 0x320) and the known turn indicators came from 0x400-0x5FF.
- Halving 0x200-0x3FF with an ignition cycle between latched results led to 0x310.
- For the last 8 IDs, then the 8 bytes, then the 8 bits, the speedometer was used as a step counter (20, 40 ... 160 km/h) so the observer only had to read the needle when the lamp came on.

During the sweep of 0x600-0x7FF the MIU's own 0x6AA `BA` variant changed byte 3 from `02` to `03`, so something in that range is received too (no visible effect).

Second full sweep, all IDs 0x000-0x7FF, data `80 55 55 55 55 55 55 55` and `80 AA AA AA AA AA AA AA` (every bit set once, never all at once), known IDs 0x310/0x320/0x410/0x4A0 skipped: **nothing new** on the cluster, and no change in the MIU's own frames. So on the I-bus this MIU reacts to 0x310, 0x320, 0x410 and 0x4A0 only; everything else (rpm, coolant, check engine, ABS, oil, other lamps) must come from the P-bus or the hardwired lamp pins.

## 6. Not done yet

- **P-bus** (pins 17 = bus+, 9 = bus−, ~10× faster than the I-bus, probably 500 kbit/s): the ECM sends rpm and coolant temperature there, so the tachometer and temperature gauge need it. On this bench the pins were too tight to solder; the plan is to get an original harness connector.
- Single door bits, other warning lamps (pins 6, 7, 11–15, 22 are hardwired lamp inputs per WIS).
- Meaning of 0x620 and the 0x6AA variants.

## Sources

- Tomi Liljemark, "Reverse-Engineering the Saab 9-3 Instrumentation Bus (I-BUS)": https://pikkupossu.1g.fi/tomi/projects/i-bus/i-bus.html (offline; archived copy: https://web.archive.org/web/2021/http://pikkupossu.1g.fi/tomi/projects/i-bus/i-bus.html)
- Saab WIS, 9-5 MY2005 main instrument unit, test readings / pin assignment: https://saabwisonline.com/9-5-9600/2005/3-electrical-system/main-instrument-unit/technical-data/test-readings-control-module-connections
- Saab WIS, bus messages of the main instrument unit: https://saabwisonline.com/9-5-9600/2005/3-electrical-system/main-instrument-unit/technical-description/bus-message-main-instrument-unit
- Saab WIS, power supply (+15 wakes the MIU): https://saabwisonline.com/9-5-9600/2005/3-electrical-system/main-instrument-unit/technical-description/power-supply
- BlueSaab (I-bus IDs, 47.619 kbit/s): https://github.com/kveilands/BlueSaab/blob/master/SaabCan.h
- MCP2515 settings for 47.619 kbit/s: https://github.com/ihitsov/Radio-Code-fix-SAAB-9-5
