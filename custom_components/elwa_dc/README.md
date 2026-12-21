# ELWA-DC Home Assistant Integration

A [Home Assistant](https://www.home-assistant.io/) custom integration for the
[elwa-dc](../../README.md) daemon. It talks to the daemon's REST API
(`GET /api/status`, `POST /api/start`) and creates **all** entities
automatically — no YAML, no MQTT, no broker.

## Entities

Created under a single **ELWA-DC** device:

- **Sensors** — water temperatures (incl. min/max), target temperatures,
  device temperature, solar power/current/voltage (power is shown in W),
  solar/grid energy (heute + gesamt, ready for the Energy dashboard),
  insulation measurement, operating days, plus diagnostic sensors for status,
  firmware and serial number.
- **Binary sensors** — DC disconnector, DC relay, AC relay.
- **Button** — *Start* (sends `POST /api/start`, then refreshes).

Values refresh every 60 s (the daemon's own device poll interval); the
integration only ever reads the daemon's cache, never the serial device.

## Installation

### Via HACS (recommended)

1. HACS → ⋮ → **Custom repositories** → add this repository, category
   **Integration**.
2. Install **ELWA-DC**, then restart Home Assistant.

### Manual

Copy the `elwa_dc/` folder from this directory into your Home Assistant
config's `custom_components/` folder, so that you end up with:

```
<config>/custom_components/elwa_dc/__init__.py
<config>/custom_components/elwa_dc/manifest.json
...
```

Then restart Home Assistant.

## Setup

1. Make sure the elwa-dc daemon is running and reachable, e.g.
   `curl http://<host>:3000/api/status`.
2. In HA: **Settings → Devices & Services → Add Integration → "ELWA-DC"**.
3. Enter the daemon's base URL (e.g. `http://192.168.1.50:3000`). The config
   flow verifies the connection before saving.
4. Done — all entities appear under the new **ELWA-DC** device.

## Notes

- The daemon's API has **no authentication**; keep it on a trusted LAN (or
  bind the daemon to `127.0.0.1` and reverse-proxy it for remote access).
- Entity names are plain German strings (no translation keys). Adjust them in
  `sensor.py` / `binary_sensor.py` / `button.py` if you prefer.