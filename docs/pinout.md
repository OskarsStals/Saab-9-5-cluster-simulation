# MIU connector pinout (Saab 9-5 MY2005, per Saab WIS)

Source: WIS "Control module, main instrument unit" (22 pins) and "Test readings, control module connections":
https://saabwisonline.com/9-5-9600/2005/3-electrical-system/main-instrument-unit/technical-data/test-readings-control-module-connections

Pins used on the bench are marked **bold** and were verified by the cluster reacting as expected.

| Pin | Function | Wire colour (car harness) |
|---|---|---|
| **1** | +30 (battery, memory) | RD |
| **2** | +15 (ignition, wakes the MIU) | RD/BU |
| **3** | rear-left wheel speed (drives the speedometer) | VT |
| **4** | fuel level sender signal (0.5–3.7 V) | YE/WH |
| 5 | not connected | |
| 6, 7, 11–15, 22 | lamp and warning inputs | |
| **8** | **I-bus +** → CAN-H | GN |
| 9 | P-bus − | WH |
| **10** | fuel sender ground | GY/WH |
| **16** | **I-bus −** → CAN-L | WH |
| 17 | P-bus + | GN |
| **18** | ground | BK |
| 19–21 | not connected | |

## Connector face (back of the cluster, `photos/01-connector.jpg`)

Numbers are moulded next to the corner pins (22, 16, 15, 8, 7, 1); the PCB is also marked "22" and "16".
Looking at the back of the cluster, numbering runs **right to left**:

```
top    (7):  22  21  20  19 [18] 17 [16]
middle (8):  15  14  13  12  11 [10]  9 [ 8]
bottom (7):   7   6   5 [ 4] [ 3] [ 2] [ 1]
```

Careful: 17 (P-bus +) sits between 16 and 18, and 9 (P-bus −) next to 8.

## Bus

- I-bus: CAN 2.0A (11-bit IDs), high-speed CAN physical layer, **47.619 kbit/s**.
- P-bus: about 10× faster (WIS), electrically isolated from the I-bus. The MIU is the gateway between them.
- Termination: not found in WIS. On the bench the shield's 120 Ω terminator is on.

## Bench wiring used

| From | To | Purpose |
|---|---|---|
| PSU + 12 V (0.5 A limit) | MIU 1 and 2 | power + ignition |
| PSU − | MIU 18 | ground |
| Shield GND | MIU 18 | common ground |
| Shield CANH | MIU 8 | I-bus |
| Shield CANL | MIU 16 | I-bus |
| MIU 10 | MIU 18 | fuel sender ground |
| Arduino D6 | MIU 4 | fuel level (PWM) |
| Arduino D5 | MIU 3 | speed (square wave) |
