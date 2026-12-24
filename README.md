# WATTrouter ECO – USB read-only reader for Home Assistant

The **WATTrouter ECO** (solar surplus power regulator) has only a USB port and no public protocol.
This small Python script sends the **same read request as the official WATTconfig tool** and returns the
**total measured power** as JSON – e.g. for a Home Assistant `command_line` sensor (via SSH to the Raspberry Pi
the WATTrouter is plugged into).

> ☕ **Like it? Support the project:** [ko-fi.com/honza26255](https://ko-fi.com/honza26255) ☕ – thank you!

![Entities in Home Assistant](docs/ha-entities.png)
*What you get in Home Assistant – real entities from my installation (entity names in Czech).*

## Protocol (sniffed with usbmon, read-only)
* FTDI FT232R, **38400 8N1**
* Read request: `f1 <len> 00 <addr…> 00 10 <crc16>` – the main status block is `f1 fa 00 80 07 00 10 27 61` (250 bytes)
* Response: `b1` + 250 data bytes + 2 bytes CRC (253 B total)
* **Total power**: signed int16 little-endian at offset **165**, ×10 → W (+ = export to grid, − = import)
* The script **never writes** – no configuration or test commands are sent.

## Usage
```
pip install pyserial
python3 wattrouter_read.py   # → {"dostupny": true, "soucet_w": -1230}
```
Home Assistant (example):
```yaml
command_line:
  - sensor:
      name: WATTrouter total power
      command: "ssh pi@<rpi-ip> /usr/local/bin/wattrouter_read.py"
      value_template: "{{ value_json.soucet_w if value_json.dostupny else none }}"
      unit_of_measurement: W
      scan_interval: 15
```
If WATTconfig (or VirtualHere) is using the port, the script returns `{"dostupny": false}`.

## More projects by ZetorX

* [bosch-oven-dbus-esphome](https://github.com/HonzaZerak/bosch-oven-dbus-esphome) – Bosch Serie 8 oven without Home Connect – BSH D-Bus 2 decoded
* [samsung-washer-ww90ta-esphome](https://github.com/HonzaZerak/samsung-washer-ww90ta-esphome) – Samsung WW90TA washer – panel line sniffer
* [aeg-dryer-macs-esphome](https://github.com/HonzaZerak/aeg-dryer-macs-esphome) – AEG/Electrolux condenser dryer – MACS bus
* [acer-projector-rs232-esphome](https://github.com/HonzaZerak/acer-projector-rs232-esphome) – Acer projector – RS232 control & lamp hours
* [opentherm-boiler-esphome](https://github.com/HonzaZerak/opentherm-boiler-esphome) – OpenTherm gas boiler control (DIYLESS shield)
* [gas-meter-pulse-counter-esphome](https://github.com/HonzaZerak/gas-meter-pulse-counter-esphome) – Gas meter pulse counter, reading stored in flash
* [grundfos-upm3-pwm-monitor-esphome](https://github.com/HonzaZerak/grundfos-upm3-pwm-monitor-esphome) – Grundfos UPM3 circulation pump monitor (PWM feedback)
* [well-level-modbus-esphome](https://github.com/HonzaZerak/well-level-modbus-esphome) – Well water level & volume (RS485 Modbus)
* [robot-vacuum-door-servo-esphome](https://github.com/HonzaZerak/robot-vacuum-door-servo-esphome) – Servo door for a robot vacuum house
* [electricity-meter-dlms-esphome](https://github.com/HonzaZerak/electricity-meter-dlms-esphome) – Smart electricity meter EG.D (DLMS RS485, RJ-12)
* [tigo-taptap-usr-dr134-home-assistant](https://github.com/HonzaZerak/tigo-taptap-usr-dr134-home-assistant) – Tigo optimizers without cloud – USR-DR134 + TapTap

## Author

**ZetorX** – ☕ [ko-fi.com/honza26255](https://ko-fi.com/honza26255)

## License

MIT – see [LICENSE](LICENSE).

---
### 🇨🇿 Česky
Čtení WATTrouteru ECO přes USB (jen čtecí dotaz z WATTconfigu) – součet výkonu do Home Assistantu.
