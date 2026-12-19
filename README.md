# IoT Smart Door: Face-Recognition Lab Access Control

A Raspberry Pi door controller for a university computer lab. A camera at the
door recognises faces on-device. Authorised people unlock a servo-driven latch.
Unknown people trigger a buzzer and SMS, email and Telegram alerts with a
snapshot. Everything is managed from a real-time web dashboard.

**Stack:** Raspberry Pi Zero 2 W · Picamera2 · gpiozero/lgpio · InsightFace (ONNX Runtime) · Flask + Socket.IO · SQLite

**Timeline:** built and tested on a Raspberry Pi Zero 2 W in June 2026 as a prototype door lock,
then extended into a full lab access system. Documentation and configuration were tidied in
December 2026. The full history is in the [commit log](https://github.com/hubertnshuti/iot-smart-door/commits/main).

---

## Features

- **On-device face recognition.** InsightFace `buffalo_sc` embeddings with
  cosine-similarity matching, sized to run on a Pi Zero 2 W (no cloud calls).
- **Servo door latch.** Moves in small steps for smooth, quiet motion,
  detaches after each move to stop jitter, and relocks on a timer.
- **Access rules.** Staff always get in. Students get in only during an
  active, time-limited grant, given by an admin or requested through the
  student portal.
- **Intruder alerts.** Buzzer, plus SMS (Infobip), email and Telegram with
  the snapshot attached. Alerts are sent on background threads, so door
  logic never blocks.
- **Web dashboard.** Live camera feed, door status, manual open/lock,
  live event stream over Socket.IO, filterable logs with CSV export.
- **Hardware abstraction.** Mock camera and GPIO implementations are picked
  automatically when not on a Pi, so the full system runs on a laptop.

## Architecture

```mermaid
flowchart LR
    CAM[Pi Camera] --> CL[Camera thread]
    CL --> RL[Recognition loop<br/>InsightFace]
    RL -->|match + active grant| HW[Door hardware<br/>servo · buzzer]
    RL -->|unknown / no grant| NT[Notifier<br/>SMS · email · Telegram]
    RL --> DB[(SQLite)]
    RL -->|Socket.IO events| WEB[Flask web app<br/>admin + student portals]
    WEB --> DB
    WEB -->|manual open/lock| HW
```

One process runs three parts: a camera capture thread, a recognition loop
that checks every Nth frame, and the Flask/Socket.IO web server. Hardware and
camera sit behind small interfaces (`DoorHardwareBase`, `CameraBase`) with
real and mock versions.

**Access decision:**

| Face | Result |
|------|--------|
| Staff | Unlock, log *Granted* |
| Student with an active grant | Unlock, log *Granted* with the class or reason |
| Student without a grant | Short buzz, alert, log *Denied* |
| Unknown | 3 s alarm, snapshot, SMS/email/Telegram alert, log *Denied* |

A per-person cooldown (default 15 s) stops repeat triggers.

## Hardware

| Part | Notes |
|------|-------|
| Raspberry Pi Zero 2 W | Raspberry Pi OS Bookworm |
| Raspberry Pi Camera | CSI ribbon port |
| MG995 servo | Moves the door latch; **powered from a separate 5 V 2 A supply** |
| Active buzzer | Alarm |

### Wiring (BCM numbering)

| Component | GPIO | Physical pin |
|-----------|------|--------------|
| Servo signal (orange) | GPIO 18 | 12 |
| Buzzer + | GPIO 17 | 11 |
| Buzzer − | GND | 6 |
| Servo VCC / GND | External 5 V supply | (ground shared with the Pi) |

> The servo supply's ground **must** be connected to a Pi GND pin. Without a
> common ground the servo jitters or does not move.

## Quick start

### On a laptop (mock hardware, webcam)

```bash
git clone https://github.com/hubertnshuti/iot-smart-door.git
cd iot-smart-door
python -m venv venv && source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env                               # optional: alert credentials
python app.py
```

Open <http://localhost:5000>. Demo logins: admin `admin` / `admin1234`,
student `DEMO/2024/001` / `demo1234`.

### On the Raspberry Pi

```bash
sudo apt install -y python3-picamera2 python3-lgpio libatlas-base-dev
python3 -m venv --system-site-packages venv && source venv/bin/activate
pip install -r requirements.txt gpiozero lgpio
python3 app.py
```

At startup it logs `RealCamera (Picamera2)` and `RealDoorHardware`. See
[docs/SETUP.md](docs/SETUP.md) for running it as a systemd service.

## Configuration

- **`config.py`:** GPIO pins, servo angles, relock delay, match
  threshold, camera resolution.
- **`.env`:** secrets and per-device values (admin password, `SECRET_KEY`,
  alert credentials). Copy from [`.env.example`](.env.example). Each alert
  channel turns on only when its credentials are set.

## Project structure

```
app.py           Entry point: camera + recognition threads, web routes
camera.py        Picamera2 / OpenCV webcam, behind one interface
hardware.py      Servo latch and buzzer (gpiozero + lgpio) / mock
face_engine.py   InsightFace detection, embedding, matching
database.py      SQLite schema and queries
notifier.py      SMS, email, Telegram alerts
config.py        GPIO pins, servo angles, thresholds; secrets from .env
templates/       Admin and student portal pages
static/          Stylesheet
docs/
  GUIDE.md       Full step-by-step build and usage guide
  SETUP.md       Dev-machine and Pi deployment notes
  SPEC.md        Database schema and access logic
```

Runtime data (database, enrolled faces, snapshots, uploads) is written to
`data/`, which is git-ignored.

## Documentation

- [Full guide](docs/GUIDE.md): hardware, wiring, setup, portals, alerts, troubleshooting
- [Setup notes](docs/SETUP.md): Windows dev setup, Pi deployment, systemd service
- [Technical spec](docs/SPEC.md): database schema, hardware abstraction, decision logic

## License

[MIT](LICENSE)
