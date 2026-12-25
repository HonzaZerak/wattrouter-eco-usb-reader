# WATTrouter ECO – USB read-only reader for Home Assistant

The **WATTrouter ECO** (solar surplus power regulator) has only a USB port and no public protocol.
This small Python script sends the **same read request as the official WATTconfig tool** and returns the
**total measured power** as JSON – e.g. for a Home Assistant `command_line` sensor (via SSH to the Raspberry Pi
the WATTrouter is plugged into).

> ☕ **Like it? Support the project:** [ko-fi.com/honza26255](https://ko-fi.com/honza26255) ☕ – thank you!

![Overview](docs/overview.png)

## What you can see in Home Assistant
**Available now (decoded):**
* **Total power L1 + L2 + L3** in W, measured by the WATTrouter's current sensors on the main supply
  (+ = export to the grid / surplus, − = import from the grid), updated every 15 s
* **Availability** – `available: false` + reason when the port is busy (WATTconfig) or unplugged

**In the data, but not decoded yet** (WATTconfig shows these, so they are in the read blocks it polls):
* power of the individual phases L1 / L2 / L3
* state and power of the outputs (SSR1–4, Relay 1–2) – e.g. how much goes into the boiler right now
* energy counters of the outputs (daily / total)

The decoding needs a sunny day with surplus (outputs switching) to match the bytes against WATTconfig.
Pull requests / captures are welcome.

## Hardware used
* **WATTrouter ECO** – regulator WRE 01/06/14 + current sensing module WT 02/10 (by SOLAR controls)
* **Raspberry Pi** (any model, or any Linux machine) with Python 3 and `pyserial`, connected with a **USB cable**
  to the WATTrouter (it shows up as `/dev/ttyUSB0`, FTDI FT232R)
* **USB cable A–B** (the common "printer" cable) – the WATTrouter has a USB-B socket
* Longer distance: an **active USB extension cable** – tested with ~15 m, works reliably
* Home Assistant reads the script over SSH (`command_line` sensor)

| Raspberry Pi | USB A–B cable |
|---|---|
| <img src="https://upload.wikimedia.org/wikipedia/commons/thumb/f/f1/Raspberry_Pi_4_Model_B_-_Side.jpg/500px-Raspberry_Pi_4_Model_B_-_Side.jpg" width="320"> | <img src="https://upload.wikimedia.org/wikipedia/commons/thumb/3/3f/USB_A_%26_B_cable.agr.jpg/500px-USB_A_%26_B_cable.agr.jpg" width="320"> |
| *Raspberry Pi 4 – photo © [Laserlicht](https://commons.wikimedia.org/wiki/File:Raspberry_Pi_4_Model_B_-_Side.jpg), CC BY-SA 4.0* | *USB A (left) and B plug – photo © [ArnoldReinhold](https://commons.wikimedia.org/wiki/File:USB_A_%26_B_cable.agr.jpg), CC BY-SA 4.0* |

The WATTrouter ECO itself: see the product page at [solarcontrols.cz](https://www.solarcontrols.cz/).

![Entities in Home Assistant](docs/ha-entities.png)
*What you get in Home Assistant – the real entity from my installation, shown with example values.*

### What the values mean
| Value | Meaning |
|---|---|
| **WATTrouter total power** (W) | Sum of the power on all three phases L1 + L2 + L3 at the house supply, measured by the WATTrouter's current sensors. Resolution 10 W, updated every 15 s. |
| **+1,850 W** (positive) | **Surplus** – the house sends 1.85 kW to the grid. This is the power the WATTrouter can push into the boiler / heaters. |
| **−2,300 W** (negative) | **Import** – the house takes 2.3 kW from the grid (no or too little solar power). |
| **0 W** | Balanced – nothing flows to or from the grid (e.g. a home battery covers the consumption, or the WATTrouter already uses all the surplus). |
| **Available (attribute)** `Yes` / `No` | `No` = the script could not read the WATTrouter: the USB port is used by WATTconfig, or the cable is unplugged. The reason is in the `reason` attribute and the sensor shows *unavailable*. |

Script output (JSON) behind the sensor:
```json
{"available": true, "total_w": 1850}
{"available": false, "reason": "port busy (WATTconfig) or unplugged"}
```

## Protocol (sniffed with usbmon, read-only)
* FTDI FT232R, **38400 8N1**
* Read request: `f1 <len> 00 <addr…> 00 10 <crc16>` – the main status block is `f1 fa 00 80 07 00 10 27 61` (250 bytes)
* Response: `b1` + 250 data bytes + 2 bytes CRC (253 B total)
* **Total power**: signed int16 little-endian at offset **165**, ×10 → W (+ = export to grid, − = import)
* The script **never writes** – no configuration or test commands are sent.

## Usage
```
pip install pyserial
python3 wattrouter_read.py   # → {"available": true, "total_w": -1230}
```
Home Assistant (example):
```yaml
command_line:
  - sensor:
      name: WATTrouter total power
      command: "ssh pi@<rpi-ip> /usr/local/bin/wattrouter_read.py"
      value_template: "{{ value_json.total_w if value_json.available else none }}"
      unit_of_measurement: W
      scan_interval: 15
```
If WATTconfig (or VirtualHere) is using the port, the script returns `{"available": false}`.

## Troubleshooting
* `{"available": false, "reason": "port busy …"}` – WATTconfig (or a USB-over-IP tool such as VirtualHere) is using the port; release it.
* `invalid response` – check the baud rate (38400) and that `/dev/ttyUSB0` is really the WATTrouter (FTDI FT232R).
* Run the script by hand first: `python3 wattrouter_read.py`.

## ⚠️ Safety & disclaimer
* The script only sends the **read** request captured from WATTconfig – it never writes settings. Do not add other commands.
* Not affiliated with SOLAR controls. "WATTrouter" is a trademark of its owner, used only to describe compatibility. **At your own risk.**

## More projects by OLAF

* [bosch-oven-dbus-esphome](https://github.com/Olaf-laboratory/bosch-oven-dbus-esphome) – Bosch Serie 8 oven without Home Connect – BSH D-Bus 2 decoded
* [samsung-washer-ww90ta-esphome](https://github.com/Olaf-laboratory/samsung-washer-ww90ta-esphome) – Samsung WW90TA washer – panel line sniffer
* [aeg-dryer-macs-esphome](https://github.com/Olaf-laboratory/aeg-dryer-macs-esphome) – AEG/Electrolux condenser dryer – MACS bus
* [acer-projector-rs232-esphome](https://github.com/Olaf-laboratory/acer-projector-rs232-esphome) – Acer projector – RS232 control & lamp hours
* [viessmann-vitodens-opentherm-esphome](https://github.com/Olaf-laboratory/viessmann-vitodens-opentherm-esphome) – Viessmann Vitodens 111-W boiler – OpenTherm control (DIYLESS shield)
* [gas-meter-pulse-counter-esphome](https://github.com/Olaf-laboratory/gas-meter-pulse-counter-esphome) – Gas meter pulse counter, reading stored in flash
* [grundfos-upm3-pwm-monitor-esphome](https://github.com/Olaf-laboratory/grundfos-upm3-pwm-monitor-esphome) – Grundfos UPM3 circulation pump monitor (PWM feedback)
* [electricity-meter-dlms-esphome](https://github.com/Olaf-laboratory/electricity-meter-dlms-esphome) – Smart electricity meter EG.D (DLMS RS485, RJ-12)
* [tigo-taptap-usr-dr134-home-assistant](https://github.com/Olaf-laboratory/tigo-taptap-usr-dr134-home-assistant) – Tigo optimizers without cloud – USR-DR134 + TapTap
* [tapo-c200-unbrick-uart-recovery](https://github.com/Olaf-laboratory/tapo-c200-unbrick-uart-recovery) – Tapo C200 v1 unbrick – UART console + hidden Ethernet recovery
* [solax-ev-charger-solar-home-assistant](https://github.com/Olaf-laboratory/solax-ev-charger-solar-home-assistant) – SolaX X3-HAC EV charger – smart solar & off-peak charging (blueprints)
* [home-assistant-voice-pe-custom-wake-word](https://github.com/Olaf-laboratory/home-assistant-voice-pe-custom-wake-word) – Voice PE – train your own wake word (Home Assistant add-on)

## Author

**OLAF** – ☕ [ko-fi.com/honza26255](https://ko-fi.com/honza26255)

## License

MIT – see [LICENSE](LICENSE).
