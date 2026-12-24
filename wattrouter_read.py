#!/usr/bin/env python3
# Jen ČTENÍ z WATTrouteru ECO (USB FTDI, 38400 8N1) pro Home Assistant – volá ho HA přes SSH (command_line).
# Posílá výhradně čtecí dotaz odposlechnutý z WATTconfigu (31.10.2026); žádné zápisy.
# Když port používá VirtualHere (připojený WATTconfig), /dev/ttyUSB0 neexistuje → vrátí dostupny=false.
import json, os, struct, sys, time
PORT = "/dev/ttyUSB0"
DOTAZ_HLAVNI = bytes.fromhex("f1fa00800700102761")   # čtení hlavního stavového bloku (250 B)
def vystup(d): print(json.dumps(d)); sys.exit(0)
if not os.path.exists(PORT): vystup({"dostupny": False, "duvod": "port obsazen (WATTconfig) nebo odpojen"})
try:
    import serial
    with serial.Serial(PORT, 38400, bytesize=8, parity="N", stopbits=1, timeout=0.5) as s:
        s.reset_input_buffer(); s.write(DOTAZ_HLAVNI)
        buf = b""; konec = time.time() + 2
        while len(buf) < 253 and time.time() < konec: buf += s.read(253 - len(buf))
except Exception as e:
    vystup({"dostupny": False, "duvod": type(e).__name__})
if len(buf) != 253 or buf[0] != 0xB1: vystup({"dostupny": False, "duvod": f"neplatná odpověď ({len(buf)} B)"})
soucet = struct.unpack_from("<h", buf, 165)[0] * 10            # W, + = dodávka do sítě, − = odběr
vystup({"dostupny": True, "soucet_w": soucet})
