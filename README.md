# Saab 9-5 / 9-3 instrument cluster on the bench

Driving a classic Saab instrument cluster (main instrument unit, MIU) outside the car with an Arduino Uno and an MCP2515 CAN shield: reading what it says on the I-bus and making its gauges and lamps show our own data.

Tested on a **Saab 9-5 (9600) MY2005 cluster, part number 5373188**. The classic 9-3 (1998–2002) uses the same I-bus, so most of this should carry over, but only the 9-5 unit has been tested.

## What works

| Gauge / lamp | How | Status |
|---|---|---|
| Fuel gauge | voltage on pin 4 (PWM from D6), then cycle ignition | empty to full |
| Speedometer | square wave on pin 3 (wheel-speed input), 4.22 Hz per km/h | calibrated, needle within 1 km/h |
| Gauge backlight | I-bus `0x410` bytes 1..2 | dim ↔ bright |
| Odometer LCD brightness | I-bus `0x410` bytes 3..4 (light sensor) | dim ↔ bright |
| Turn indicators | I-bus `0x4A0` byte 2: bit 5 right, bit 6 left | yes |
| Rear fog lamp | I-bus `0x4A0` byte 2 bit 0 | yes |
| Doors / trunk open | I-bus `0x320` byte 1 | yes |
| Info display warning lamp | I-bus `0x310` byte 1 bit 7 (latches until ignition cycle) | yes |
| Tachometer, coolant temperature | come from the ECM on the P-bus (pins 17/9) | not yet |

Decoded from the cluster: odometer (`0x640`), vehicle speed (`0x460`), fuel (`0x630`). Details, raw values and what did *not* work: [docs/findings.md](docs/findings.md).

## Hardware

- Arduino Uno + MCP2515 CAN shield with a 16 MHz crystal (Seeed-style shield, CS on D9).
- Bench power supply, 12 V, current limit ~0.5 A. The cluster draws about 130 mA.
- A few wires. The cluster pins are tight; an original harness connector makes life easier.

## Wiring

Full pinout and a connector-face drawing: [docs/pinout.md](docs/pinout.md).

| From | To (MIU pin) | Purpose |
|---|---|---|
| PSU +12 V | 1 and 2 | +30 battery and +15 ignition (+15 wakes the cluster) |
| PSU − | 18 | ground |
| Shield GND | 18 | common ground (CAN will not work without it) |
| Shield CANH | 8 | I-bus + |
| Shield CANL | 16 | I-bus − |
| MIU 10 | 18 | fuel sender ground |
| Arduino D6 | 4 | fuel level |
| Arduino D5 | 3 | vehicle speed |

Nothing else on D5/D6. Never connect the PSU directly to an Arduino pin.

## I-bus bit rate: 47.619 kbit/s

The I-bus runs at a non-standard rate that the `mcp_can` library does not offer. The sketch starts the MCP2515 at 50 kbit/s and then writes the bit-timing registers directly (16 MHz crystal):

```
CNF1 = 0x07   BRP = 7 → TQ = 1 µs
CNF2 = 0xBF   PropSeg 8, PS1 8, BTLMODE
CNF3 = 0x03   PS2 4
→ 1 + 8 + 8 + 4 = 21 TQ = 21 µs per bit = 47.619 kbit/s, sample point 81 %
```

The cluster answered on the first try with these values.

## Firmware

`src/sniffer/main.cpp`, PlatformIO:

```
pio run -e sniffer -t upload
python tools/session.py COM10 4 1 n 10 s 2
```

`tools/session.py` sends commands and logs everything to `logs/`. Arguments after the port are pairs of `<command> <seconds to listen>`.

Serial commands (115200 baud):

| Command | Action |
|---|---|
| `4` / `5` / `1` | bit rate 47.619 (I-bus) / 500 / 125 kbit/s |
| `l` / `n` | listen-only / normal mode (acknowledges frames; the cluster only talks properly when acknowledged) |
| `s` | summary of IDs seen with last data |
| `v` | print every frame / only new or changed frames (default) |
| `T<id> <hex bytes>` | send a frame every 100 ms (up to 4 slots), `T` alone clears all |
| `F<mV>` | fuel output on D6, 0–5000 mV average |
| `K<km/h>` | speed output on D5 (needle-corrected), `K0` = off |
| `B<start> <count> <on ms> <off ms> <blocks>` | block sweep: send every ID in a block with `FF` data (hex start/count), e.g. `B0 200 5000 4000 4`; optional data bytes at the end, then decoded IDs are skipped |
| `p` | bit-rate probe |

Examples:

```
python tools/session.py COM10 4 1 n 1 "T410 80 FD 00 2C 00 00 00 00" 3 T 1   # full backlight, bright LCD
python tools/session.py COM10 4 1 n 1 "T4A0 80 00 40 00 00 00 00 00" 5 T 1   # left indicator
python tools/session.py COM10 F3700 1                                        # fuel full (then cycle ignition)
python tools/session.py COM10 K100 15 K0 1                                   # needle at 100 km/h
python tools/pcstats.py COM10                                                # live PC stats (see below)
```

## Live PC stats

`tools/pcstats.py` (needs `pip install psutil pyserial`) turns the cluster into a PC monitor:

| Cluster | Shows |
|---|---|
| speedometer | CPU load (0-100 % → 0-100 km/h, `--scale` to change) |
| doors + trunk | RAM usage as a bar graph (FL 20 %, FR 40 %, RL 60 %, RR 80 %, trunk 95 %) |
| left indicator | blinks on disk activity |
| right indicator | blinks on network activity |
| rear fog lamp | CPU above 90 % |

This adds kilometres to the odometer while it runs (see below).

## Things to know

- **Speed tests add real kilometres to the odometer.** The cluster counts distance from the wheel-speed input and stores it. Keep speed tests short.
- The fuel gauge is heavily damped. It takes a fast reading when +15 (pin 2) is switched off and on.
- The speedometer needle needs 10–15 s to settle.
- The cluster keeps the last backlight value after you stop sending `0x410`.
- Some IDs and bit positions on this 9-5 differ from published 9-3 descriptions (turn indicator bits, odometer width). Check against your own capture.

## Credits and sources

- Tomi Liljemark's I-bus reverse engineering (9-3), the base for most IDs: https://web.archive.org/web/2021/http://pikkupossu.1g.fi/tomi/projects/i-bus/i-bus.html
- Saab WIS (pinout, which module sends what): https://saabwisonline.com/9-5-9600/2005/3-electrical-system/main-instrument-unit/
- BlueSaab: https://github.com/kveilands/BlueSaab
- ihitsov/Radio-Code-fix-SAAB-9-5 (MCP2515 at 47.619 kbit/s): https://github.com/ihitsov/Radio-Code-fix-SAAB-9-5

## License

MIT, see [LICENSE](LICENSE).
