"""HTTP client for the elwa-dc daemon's REST API."""

from __future__ import annotations

import aiohttp


class ElwaDcApiError(Exception):
    """Raised when the daemon cannot be reached or returns unusable data."""


class ElwaDcApi:
    """Talk to an elwa-dc daemon (``GET /api/status``, ``POST /api/start``).

    The daemon serves the cached device status as JSON and exposes the start
    action as a POST; it needs no authentication and no request payload.
    """

    def __init__(self, session: aiohttp.ClientSession, url: str) -> None:
        """Initialize the client against the daemon's base ``url``."""
        self._session = session
        self.url = url.rstrip("/")

    async def async_fetch_status(self) -> dict:
        """Return the daemon's current status as a dict.

        Raises :class:`ElwaDcApiError` if the daemon is unreachable, answers
        with an HTTP error, or returns something that is not a JSON object.
        """
        try:
            async with self._session.get(f"{self.url}/api/status") as resp:
                resp.raise_for_status()
                return await resp.json()
        except (aiohttp.ClientError, TimeoutError, ValueError) as err:
            raise ElwaDcApiError(
                f"Status von {self.url} nicht abrufbar: {err}"
            ) from err

    async def async_start(self) -> None:
        """Ask the daemon to start the device (``POST /api/start``).

        Raises :class:`ElwaDcApiError` if the request fails.
        """
        try:
            async with self._session.post(f"{self.url}/api/start") as resp:
                resp.raise_for_status()
        except (aiohttp.ClientError, TimeoutError, ValueError) as err:
            raise ElwaDcApiError(
                f"Startbefehl an {self.url} fehlgeschlagen: {err}"
            ) from err