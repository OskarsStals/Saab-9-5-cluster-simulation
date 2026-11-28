# saab-95-miu

Saab 9-5 (MY2005) instrumentu panelis (MIU 5373188) uz galda: I-bus (CAN 47,619 kbit/s) atšifrēšana un savi dati rādītājos.

- `DECISIONS.md` - mērķis, stāvoklis, nākamais solis
- `docs/pinout.md` - kontakti un zināmie ID (pēc Saab WIS)
- `src/sniffer/` - CAN klausītājs (Arduino Uno + MCP2515), `pio run -e sniffer -t upload`
- `tools/session.py` - komandas uz klausītāju un žurnāls mapē `logs/`
