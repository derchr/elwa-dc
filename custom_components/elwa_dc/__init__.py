"""The ELWA-DC integration."""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import ElwaDcApi
from .const import CONF_URL, PLATFORMS
from .coordinator import ElwaDcCoordinator


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up ELWA-DC from a config entry."""
    api = ElwaDcApi(async_get_clientsession(hass), entry.data[CONF_URL])
    coordinator = ElwaDcCoordinator(hass, entry, api)
    # Fails the setup (and makes HA retry it) if the daemon is unreachable.
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)