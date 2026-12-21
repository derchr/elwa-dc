"""FastAPI web interface for the ELWA-DC daemon."""

import asyncio
import logging
from contextlib import asynccontextmanager, suppress
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse, PlainTextResponse
from fastapi.templating import Jinja2Templates

from .device import DEFAULT_SERIAL_PORT, Status, get_status_from_device, start_device

log = logging.getLogger(__name__)

POLL_INTERVAL_SECS = 5 * 60  # same as the Rust version

templates = Jinja2Templates(directory=str(Path(__file__).parent / "templates"))


def _fmt(value: object) -> str:
    """Render a value like Rust's ``Display``: no trailing ``.0``, bools lowercase.

    Floats are rounded to 10 significant digits so binary arithmetic
    artifacts (e.g. ``0.21729 * 1000 == 217.29000000000002``) stay hidden,
    mirroring what Rust's f32 ``Display`` did implicitly.
    """
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, float):
        if value == int(value):
            return str(int(value))
        return f"{value:.10g}"
    return str(value)


templates.env.filters["fmt"] = _fmt


def create_app(serial_port: str = DEFAULT_SERIAL_PORT, dummy: bool = False) -> FastAPI:
    """Build the ELWA-DC web app for the device on ``serial_port``.

    With ``dummy`` set, no hardware is required and a canned sample status
    is served instead of querying the serial device.
    """
    # Last successfully fetched status, served as fallback while the device
    # is unreachable.
    cached_status: Status | None = None

    async def poll_device() -> None:
        nonlocal cached_status
        while True:
            log.info("Periodic data fetch")
            try:
                cached_status = await asyncio.to_thread(
                    get_status_from_device, serial_port, dummy
                )
            except Exception as exc:
                log.warning("Periodic fetch failed: %s", exc)
            await asyncio.sleep(POLL_INTERVAL_SECS)

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        task = asyncio.create_task(poll_device())
        yield
        task.cancel()
        with suppress(asyncio.CancelledError):
            await task

    app = FastAPI(title="ELWA-DC", lifespan=lifespan)

    @app.get("/", response_class=HTMLResponse)
    async def index(request: Request):
        nonlocal cached_status
        log.info("Fetch new data")
        try:
            cached_status = await asyncio.to_thread(
                get_status_from_device, serial_port, dummy
            )
        except Exception as exc:
            if cached_status is None:
                raise HTTPException(
                    status_code=500,
                    detail=f"Device state not yet fetched: {exc}",
                ) from exc
            log.warning("Live read failed, serving cached status: %s", exc)

        return templates.TemplateResponse(
            request, "index.html", {"status": cached_status}
        )

    @app.post("/start")
    async def start():
        log.info("Start device")
        await asyncio.to_thread(start_device, serial_port, dummy)
        return PlainTextResponse("Device started")

    return app