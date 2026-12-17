<!-- ironman-theme -->
<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:2B0000,50:8B0000,100:C62828&height=120&section=header" width="100%" alt="" />

<img src="https://raw.githubusercontent.com/Sravan-tony/Sravan-tony/main/assets/arc-reactor.svg" width="80" alt="Arc reactor" />

<h1>EEG Brain-Controlled Robot</h1>

Drive a robot with your concentration: a consumer EEG headset streams attention levels over Bluetooth, and the robot moves when you focus.

![Arduino](https://img.shields.io/badge/-Arduino-B71C1C?style=flat-square) ![Raspberry Pi](https://img.shields.io/badge/-Raspberry%20Pi-B71C1C?style=flat-square) ![Python](https://img.shields.io/badge/-Python-B71C1C?style=flat-square) ![C++](https://img.shields.io/badge/-C++-B71C1C?style=flat-square) ![Bluetooth](https://img.shields.io/badge/-Bluetooth-B71C1C?style=flat-square) ![EEG](https://img.shields.io/badge/-EEG-B71C1C?style=flat-square)

</div>

<!-- TODO: record a 10–20 s demo, save it as docs/demo.gif, then add this line here:
![Demo](docs/demo.gif) -->

## Mission briefing · Overview
A NeuroSky-based headset (Brainsense / MindWave) outputs ThinkGear packets with eSense *attention* and *meditation* values (0–100) and eye-blink strength. This project parses that binary protocol and maps mental state to motion. Two implementations are included: an **Arduino** version (HC-05 paired to the headset) and a **Raspberry Pi** version (built-in Bluetooth via RFCOMM) that adds blink-to-turn and a live EEG monitor.

## Capabilities · Features
- ThinkGear packet parser with sync detection, length check and checksum validation
- Attention ≥ threshold → forward; strong eye-blink → turn (Pi version)
- Fail-safe: robot stops whenever the headset reports poor signal contact
- Live attention/meditation plot + CSV logging to tune the threshold per person
- Unit tests for the parser using synthetic packets — no hardware required

## Systems diagram · Architecture
```mermaid
flowchart TD
  H[EEG headset] -- Bluetooth SPP 57600 --> P[ThinkGear parser]
  P --> S{signal OK?}
  S -- no --> STOP[Stop motors]
  S -- yes --> D{"attention >= 60?"}
  D -- yes --> F[Forward]
  D -- no --> STOP
  P -- "blink >= 80" --> T[Turn]
  F & T & STOP --> M[L298N + DC motors]
```

## Components · Hardware
- Brainsense / NeuroSky MindWave Mobile EEG headset
- Arduino Uno + HC-05 (configured as master, bound to headset MAC, 57600 baud) **or** Raspberry Pi 3/4/5
- L298N motor driver, 2WD chassis, 7.4 V battery

| Signal | Arduino | Raspberry Pi (BCM) |
|---|---|---|
| L298N ENA / ENB | D5 / D3 | — (jumpers on) |
| IN1, IN2 | D6, D7 | 17, 18 |
| IN3, IN4 | D8, D9 | 22, 23 |
| HC-05 TX | D0 (RX) | — |

## Boot sequence · Getting started
**Arduino:** open `arduino/eeg_robot/eeg_robot.ino`, upload (disconnect HC-05 TX from D0 while uploading).

**Raspberry Pi:**
```bash
bluetoothctl            # scan on, pair <MAC>, trust <MAC>
sudo rfcomm bind 0 <MAC>
cd raspberry-pi && pip install -r requirements.txt
```

## Flight controls · Usage
```bash
cd raspberry-pi
python eeg_monitor.py /dev/rfcomm0   # watch your attention values first
python robot.py                      # then drive
```

## Blueprint · Project structure
```
arduino/eeg_robot/eeg_robot.ino   Arduino implementation
raspberry-pi/thinkgear.py          protocol parser
raspberry-pi/robot.py              robot control loop
raspberry-pi/eeg_monitor.py        live plot + CSV log
tests/test_thinkgear.py            parser unit tests
docs/                              demo media
```

## Engineering notes · Design decisions
- **Parse the raw protocol instead of using a vendor SDK** so the same logic runs on an 8-bit Arduino and on Linux.
- **Checksum and length validation before trusting any value**: a corrupted packet could otherwise start the motors.
- **Stop on poor signal** rather than holding the last command: loss of contact must be safe.
- Multi-byte rows (raw wave 0x80, EEG power 0x83) are skipped by their length byte so unknown codes can't desync the parser.

## Diagnostics · Testing
```bash
pip install pytest
pytest
```
Tests build valid and corrupted packets in memory and check parsed values, checksum rejection and missing-sync handling.

## Flight data · Results
<!-- TODO: fill with your own measurements after running the project -->
| Metric | Value |
|---|---|
| Typical attention while relaxed / focused | _TODO_ |
| Threshold chosen | _TODO_ |
| Time to start moving after focusing | _TODO_ |
| Packets dropped (bad checksum) per minute | _TODO_ |

## Debrief · Challenges & what I learned
<!-- TODO: write 3–4 bullets in your own words: what broke, how you debugged it, what you'd do differently.
     Interviewers ask about this section more than any other. -->
-
-
-

## Next upgrades · Future work
- Use the 8-band EEG power values with a small classifier for left/right intent
- Speed proportional to attention instead of on/off
- Android app for headset pairing and threshold tuning

## Other suits · Related
Part of my [embedded & AI project collections](https://github.com/Sravan-tony/raspberry-pi-iot-projects): [Arduino](https://github.com/Sravan-tony/arduino-projects) · [Raspberry Pi & IoT](https://github.com/Sravan-tony/raspberry-pi-iot-projects) · [AI & ML](https://github.com/Sravan-tony/ai-ml-projects)

## License
MIT

<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:C62828,50:8B0000,100:2B0000&height=80&section=footer" width="100%" alt="" />

</div>
