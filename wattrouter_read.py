#!/usr/bin/env python3
# READ-ONLY reader for the WATTrouter ECO (USB FTDI, 38400 8N1) for Home Assistant (e.g. command_line over SSH).
# Sends only the read request sniffed from WATTconfig; never writes anything.
# If the port is in use (WATTconfig / VirtualHere) or unplugged, /dev/ttyUSB0 is missing → returns available=false.
import json, os, struct, sys, time
PORT = "/dev/ttyUSB0"
READ_MAIN_BLOCK = bytes.fromhex("f1fa00800700102761")   # read the main status block (250 B)
def out(d): print(json.dumps(d)); sys.exit(0)
if not os.path.exists(PORT): out({"available": False, "reason": "port busy (WATTconfig) or unplugged"})
try:
    import serial
    with serial.Serial(PORT, 38400, bytesize=8, parity="N", stopbits=1, timeout=0.5) as s:
        s.reset_input_buffer(); s.write(READ_MAIN_BLOCK)
        buf = b""; deadline = time.time() + 2
        while len(buf) < 253 and time.time() < deadline: buf += s.read(253 - len(buf))
except Exception as e:
    out({"available": False, "reason": type(e).__name__})
if len(buf) != 253 or buf[0] != 0xB1: out({"available": False, "reason": f"invalid response ({len(buf)} B)"})
total = struct.unpack_from("<h", buf, 165)[0] * 10            # W, + = export to grid, − = import
out({"available": True, "total_w": total})
