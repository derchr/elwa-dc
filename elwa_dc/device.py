"""Serial protocol and status parsing for the ELWA-DC device.

The device is queried over a serial connection (default ``/dev/ttyUSB0``,
9600 baud). Sending ``rs\\r\\n`` makes it answer with a single tab-separated
line whose fields are mapped positionally via :class:`StatusTag`. Sending
``ssd\\r\\n`` starts the device.
"""

import base64
import logging
from datetime import datetime
from enum import Enum, auto

import serial
from pydantic import BaseModel

log = logging.getLogger(__name__)

DEFAULT_SERIAL_PORT = "/dev/ttyUSB0"
SERIAL_BAUDRATE = 9600
# Upper bound for waiting on the device's answer; reads return as soon as
# the response line is complete, so this only affects the failure case.
SERIAL_TIMEOUT_SECS = 1.0

# Canned status line for dummy mode (no hardware required).
_DUMMY_SAMPLE = (
    "ZHIJVjEuMzEJMzUJMTIJMQkxCTEJMjM1CTE3NQkyNDUJNzU5CTY1MAkyNQk5MAkxODkuNQkxOTAuMDMJ"
    "MS4xNDM1CTIxNy4yOQk3NzgJOTE3MjUJMAktNwk3LjkJNTI1CTM2OAkzNTgJMjQwCTEJMTIwMTAwMjMwMjEwMDAyMwk3NTkJNg0K"
)


class StatusTag(Enum):
    """Positional fields of the tab-separated status line, in device order.

    The ``Dummy*`` entries are unused/reserved fields kept only so the named
    fields stay at their correct positions.
    """

    DUMMY0 = auto()
    FIRMWARE = auto()
    BETRIEBSTAG = auto()
    STATUS = auto()
    DC_TRENNER = auto()
    DC_RELAIS = auto()
    AC_RELAIS = auto()
    WASSERTEMP = auto()
    WASSERTEMP_MIN = auto()
    WASSERTEMP_MAX = auto()
    SOLLTEMP_SOLAR = auto()
    SOLLTEMP_NETZ = auto()
    GERATETEMP = auto()
    ISO_MESSUNG = auto()
    SOLARSPANNUNG = auto()
    DUMMY5 = auto()
    SOLARSTROM = auto()
    SOLARLEISTUNG = auto()
    SOLARENERGIE_HEUTE = auto()
    SOLARENERGIE_GESAMT = auto()
    NETZENERGIE_HEUTE = auto()
    DUMMY6 = auto()
    DUMMY7 = auto()
    DUMMY8 = auto()
    DUMMY9 = auto()
    DUMMY10 = auto()
    DUMMY11 = auto()
    DUMMY12 = auto()
    SERIENNUMMER = auto()
    DUMMY13 = auto()


class Status(BaseModel):
    """Parsed device status with units converted to human-friendly scales."""

    zuletzt_aktualisiert: str

    # Wasser
    wassertemp: float  # °C
    wassertemp_min: float  # °C
    wassertemp_max: float  # °C
    solltemp_solar: float  # °C
    solltemp_netz: float  # °C

    # Solar aktuell
    solarspannung: float  # V
    solarstrom: float  # A
    solarleistung: float  # kW

    # Historie
    solarenergie_heute: float  # kWh
    solarenergie_gesamt: float  # kWh
    netzenergie_heute: float  # kWh

    # Zustand
    iso_messung: int
    geraetetemp: float  # °C
    status: int
    dc_trenner: bool
    dc_relais: bool
    ac_relais: bool

    # Misc
    betriebstag: int
    firmware: str
    seriennummer: str


def read_device(port: str = DEFAULT_SERIAL_PORT, dummy: bool = False) -> bytes:
    """Send the ``rs`` command and return the raw status line."""
    if dummy:
        return base64.b64decode(_DUMMY_SAMPLE)

    with serial.Serial(port, SERIAL_BAUDRATE, timeout=SERIAL_TIMEOUT_SECS) as ser:
        ser.write(b"rs\r\n")
        data = ser.readline()
        if not data:
            raise TimeoutError(f"Gerät auf {port} hat nicht geantwortet")
        return data


def start_device(port: str = DEFAULT_SERIAL_PORT, dummy: bool = False) -> None:
    """Send the ``ssd`` command to start the device."""
    if dummy:
        log.info("Dummy mode: skipping start command")
        return

    with serial.Serial(port, SERIAL_BAUDRATE, timeout=SERIAL_TIMEOUT_SECS) as ser:
        ser.write(b"ssd\r\n")


def get_status_from_device(
    port: str = DEFAULT_SERIAL_PORT, dummy: bool = False
) -> Status:
    """Read the current device status, parse it and convert the units."""
    data = read_device(port, dummy)
    line = data.decode("utf-8").strip()
    fields = line.split("\t")

    if len(fields) < len(StatusTag):
        raise ValueError(
            f"Gerät lieferte {len(fields)} Felder, "
            f"erwartet werden mindestens {len(StatusTag)}"
        )

    m = dict(zip(StatusTag, fields))
    return Status(
        zuletzt_aktualisiert=datetime.now().astimezone().isoformat(sep=" "),
        wassertemp=float(m[StatusTag.WASSERTEMP]) / 10.0,
        wassertemp_min=float(m[StatusTag.WASSERTEMP_MIN]) / 10.0,
        wassertemp_max=float(m[StatusTag.WASSERTEMP_MAX]) / 10.0,
        solltemp_solar=float(m[StatusTag.SOLLTEMP_SOLAR]) / 10.0,
        solltemp_netz=float(m[StatusTag.SOLLTEMP_NETZ]) / 10.0,
        solarspannung=float(m[StatusTag.SOLARSPANNUNG]),
        solarstrom=float(m[StatusTag.SOLARSTROM]),
        # Round to the device's transmission resolution (0.01 W / 1 Wh) so
        # binary division artifacts (e.g. 0.21728999999999998) stay out of
        # the UI and future JSON API.
        solarleistung=round(float(m[StatusTag.SOLARLEISTUNG]) / 1000.0, 5),
        solarenergie_heute=round(float(m[StatusTag.SOLARENERGIE_HEUTE]) / 1000.0, 3),
        solarenergie_gesamt=round(float(m[StatusTag.SOLARENERGIE_GESAMT]) / 1000.0, 3),
        netzenergie_heute=round(float(m[StatusTag.NETZENERGIE_HEUTE]) / 1000.0, 3),
        iso_messung=int(m[StatusTag.ISO_MESSUNG]),
        geraetetemp=float(m[StatusTag.GERATETEMP]),
        status=int(m[StatusTag.STATUS]),
        dc_trenner=int(m[StatusTag.DC_TRENNER]) != 0,
        dc_relais=int(m[StatusTag.DC_RELAIS]) != 0,
        ac_relais=int(m[StatusTag.AC_RELAIS]) != 0,
        betriebstag=int(m[StatusTag.BETRIEBSTAG]),
        firmware=m[StatusTag.FIRMWARE],
        seriennummer=m[StatusTag.SERIENNUMMER],
    )