"""Button platform for the ELWA-DC integration."""

from __future__ import annotations

from homeassistant.components.button import ButtonEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .api import ElwaDcApiError
from .coordinator import ElwaDcCoordinator
from .entity import ElwaDcEntity


class ElwaDcStartButton(ElwaDcEntity, ButtonEntity):
    """Press to ask the daemon to start the device."""

    _attr_name = "Start"

    def __init__(self, coordinator: ElwaDcCoordinator) -> None:
        """Initialize the start button."""
        super().__init__(coordinator, "start")

    async def async_press(self) -> None:
        """Send the start command, then refresh so the UI reflects it."""
        try:
            await self.coordinator.api.async_start()
        except ElwaDcApiError as err:
            raise HomeAssistantError(str(err)) from err
        await self.coordinator.async_request_refresh()


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the ELWA-DC start button."""
    coordinator: ElwaDcCoordinator = entry.runtime_data
    async_add_entities([ElwaDcStartButton(coordinator)])