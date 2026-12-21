"""Constants for the ELWA-DC integration."""

from __future__ import annotations

from datetime import timedelta

from homeassistant.const import Platform

DOMAIN = "elwa_dc"
CONF_URL = "url"

DEFAULT_NAME = "ELWA-DC"
DEFAULT_URL = "http://localhost:3000"

# The daemon refreshes its device cache on its own --poll-interval (default
# 60 s). Polling the cache at the same rate keeps entities current without
# adding load on the serial device; polling faster would only re-read the
# same cached value.
UPDATE_INTERVAL = timedelta(seconds=60)

PLATFORMS: list[Platform] = [
    Platform.SENSOR,
    Platform.BINARY_SENSOR,
    Platform.BUTTON,
]

# Device-registry defaults; adjust to match your hardware.
DEVICE_MODEL = "ELWA-DC"