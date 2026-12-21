# Home Assistant Integration

The `elwa-dc` daemon exposes a small JSON API that Home Assistant can consume
with the built-in **RESTful** integration — no custom component or HACS
install needed.

> **Complete ready-to-use config:** [`examples/home-assistant.yaml`](../examples/home-assistant.yaml)
> — package-ready, with all sensors, binary sensors and the optional start
> button. The snippets below are illustrative.

## Prerequisites

1. The daemon is running and reachable from your Home Assistant instance:
   `http://<elwa-dc-host>:3000` (use `localhost` if both run on the same box).
2. Sanity check — this should return JSON:

   ```bash
   curl http://<elwa-dc-host>:3000/api/status
   ```

> **Note:** the API has no authentication. Keep it on a trusted LAN, or bind
> the daemon to `127.0.0.1` (`--host 127.0.0.1`) and put a reverse proxy in
> front if you need remote access.

## 1. Sensors (telemetry)

The `rest:` block fetches `/api/status` **once** per `scan_interval` and
derives every sensor from that single response — defining many sensors costs
the daemon nothing extra. The daemon itself reads the physical device only
every `--poll-interval` seconds (default 60), so a `scan_interval` below the
poll interval just re-reads the same cached value.

```yaml
# configuration.yaml — or better, a packages/elwa_dc.yaml you include via:
#   homeassistant:
#     packages: !include_dir_named packages
rest:
  - resource: http://<elwa-dc-host>:3000/api/status
    scan_interval: 60
    sensor:
      # --- Wasser ---
      - name: "ELWA Wassertemperatur"
        unique_id: elwa_wassertemp
        value_template: "{{ value_json.wassertemp }}"
        unit_of_measurement: "°C"
        device_class: temperature
        state_class: measurement
      - name: "ELWA Solltemp Solar"
        unique_id: elwa_solltemp_solar
        value_template: "{{ value_json.solltemp_solar }}"
        unit_of_measurement: "°C"
        device_class: temperature
        state_class: measurement
      - name: "ELWA Gerätetemperatur"
        unique_id: elwa_geraetetemp
        value_template: "{{ value_json.geraetetemp }}"
        unit_of_measurement: "°C"
        device_class: temperature
        state_class: measurement
      # --- Solar aktuell ---
      - name: "ELWA Solarleistung"
        unique_id: elwa_solarleistung
        value_template: "{{ (value_json.solarleistung * 1000) | round(1) }}"
        unit_of_measurement: "W"
        device_class: power
        state_class: measurement
      - name: "ELWA Solarstrom"
        unique_id: elwa_solarstrom
        value_template: "{{ value_json.solarstrom }}"
        unit_of_measurement: "A"
        device_class: current
        state_class: measurement
      - name: "ELWA Solarspannung"
        unique_id: elwa_solarspannung
        value_template: "{{ value_json.solarspannung }}"
        unit_of_measurement: "V"
        device_class: voltage
        state_class: measurement
      # --- Historie ---
      - name: "ELWA Solarenergie heute"
        unique_id: elwa_solarenergie_heute
        value_template: "{{ value_json.solarenergie_heute }}"
        unit_of_measurement: "kWh"
        device_class: energy
        state_class: total_increasing
      - name: "ELWA Solarenergie gesamt"
        unique_id: elwa_solarenergie_gesamt
        value_template: "{{ value_json.solarenergie_gesamt }}"
        unit_of_measurement: "kWh"
        device_class: energy
        state_class: total_increasing
      - name: "ELWA Netzenergie heute"
        unique_id: elwa_netzenergie_heute
        value_template: "{{ value_json.netzenergie_heute }}"
        unit_of_measurement: "kWh"
        device_class: energy
        state_class: total_increasing
      # --- Misc ---
      - name: "ELWA Status"
        unique_id: elwa_status
        value_template: "{{ value_json.status }}"
      - name: "ELWA Betriebstag"
        unique_id: elwa_betriebstag
        value_template: "{{ value_json.betriebstag }}"
    binary_sensor:
      - name: "ELWA DC Trenner"
        unique_id: elwa_dc_trenner
        value_template: "{{ 'on' if value_json.dc_trenner else 'off' }}"
      - name: "ELWA DC Relais"
        unique_id: elwa_dc_relais
        value_template: "{{ 'on' if value_json.dc_relais else 'off' }}"
      - name: "ELWA AC Relais"
        unique_id: elwa_ac_relais
        value_template: "{{ 'on' if value_json.ac_relais else 'off' }}"
```

Every field from `/api/status` is available as `value_json.<feldname>` — add
more entries the same way. `firmware` / `seriennummer` are strings and
`zuletzt_aktualisiert` is a timestamp; use them as sensor values or expose
them via `json_attributes` if you prefer.

Restart Home Assistant (or reload *RESTful* from the ⋮ menu); the entities
then show up under their names.

## 2. The "Start" action

`POST /api/start` starts the device. Expose it as a Home Assistant service
with the **RESTful Command** integration:

```yaml
rest_command:
  elwa_dc_start:
    url: "http://<elwa-dc-host>:3000/api/start"
    method: post
```

This registers the service `rest_command.elwa_dc_start`. You can then:

- **Test it:** Developer Tools → Actions → `rest_command.elwa_dc_start` →
  Perform Action.
- **Dashboard button:** add a *Button* card and set its tap action to call
  the service `rest_command.elwa_dc_start`.
- **Automation:**

  ```yaml
  automation:
    - alias: "ELWA DC starten"
      trigger:
        - platform: state
          entity_id: input_button.elwa_dc_start   # or any trigger you like
      action:
        - action: rest_command.elwa_dc_start
  ```

## Tuning & notes

- **Data freshness** is bounded by the daemon's `--poll-interval` (how often
  it reads the physical device), not by `scan_interval`. Lower
  `--poll-interval` for faster-updating sensors, raise it to be gentler on
  the device.
- **Energy dashboard:** the `device_class: energy` + `state_class:
  total_increasing` sensors can be used as energy sources directly.
- **Grouping:** in the HA UI you can group all `ELWA …` entities under a
  single device (Settings → Devices & Services) for a tidy device page.