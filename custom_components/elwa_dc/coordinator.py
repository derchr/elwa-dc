"""Data update coordinator for the ELWA-DC integration."""

from __future__ import annotations

import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import (
    DataUpdateCoordinator,
    UpdateFailed,
)

from .api import ElwaDcApi, ElwaDcApiError
from .const import DOMAIN, UPDATE_INTERVAL

_LOGGER = logging.getLogger(__name__)


class ElwaDcCoordinator(DataUpdateCoordinator[dict]):
    """Fetch the daemon's status on an interval, shared by all entities."""

    config_entry: ConfigEntry

    def __init__(
        self,
        hass: HomeAssistant,
        entry: ConfigEntry,
        api: ElwaDcApi,
    ) -> None:
        """Initialize the coordinator."""
        super().__init__(
            hass,
            _LOGGER,
            name=DOMAIN,
            update_interval=UPDATE_INTERVAL,
        )
        self.config_entry = entry
        self.api = api

    async def _async_update_data(self) -> dict:
        """Fetch the latest status from the daemon."""
        try:
            return await self.api.async_fetch_status()
        except ElwaDcApiError as err:
            raise UpdateFailed(str(err)) from err