# Decisions and status

## Goal
Saab 9-5 instrument cluster on the bench: decode the I-bus and show our own data on the gauges
(outside temperature from an API, remaining weekly AI usage on the fuel gauge, and so on).

## Cluster
Saab 9-5 (9600), MY2005, LHD, manual, tachometer to 6000 (diesel). Part number 5373188.

## Why this cluster
- Saab WIS is public: pinout and which module sends what to the MIU.
- The MIU is woken by the +15 wire (pin 2), not by a CAN message. A Ford Mondeo Mk5 cluster tried before went to sleep without network traffic.
- Fuel gauge = analog sender voltage on pin 4, so it can be driven without CAN.

## Hardware
Arduino Uno + MCP2515 shield (16 MHz). I-bus at 47.619 kbit/s: CNF1 0x07, CNF2 0xBF, CNF3 0x03.

## Status (2026-11-28)
Wired: pins 1+2 +12 V, 18 ground, 10–18, 8/16 I-bus, 4 ← D6 (fuel), 3 ← D5 (speed).
Working (see docs/findings.md): fuel gauge, speedometer (calibrated, needle-corrected), backlight and LCD brightness (0x410),
turn indicators and rear fog lamp (0x4A0), doors (0x320).
Decoded from the MIU: 0x640 odometer, 0x460 speed, 0x630 fuel.
No effect on the I-bus: coolant (0x5C0), park lights (0x3B0), bulb warning (0x320 byte 4).
Pins 9 and 17 (P-bus) could not be soldered (no room) → get an original harness connector.

I-bus fully swept twice (FF, then 55/AA patterns): MIU reacts only to 0x310 (info lamp), 0x320 (doors), 0x410 (lighting), 0x4A0 (indicators, rear fog). Everything else needs the P-bus or lamp pins.

## Next
1. Harness connector → P-bus (pins 17/9), find rpm and coolant temperature.
2. Script that sets the fuel gauge from an external value (needs an automatic ignition cycle, e.g. a transistor or relay on pin 2).
3. Single door bits, remaining lamps.
