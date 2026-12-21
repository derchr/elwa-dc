"""Shared base entity for the ELWA-DC integration."""

from __future__ import annotations

from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DEVICE_MODEL, DOMAIN
from .coordinator import ElwaDcCoordinator


class ElwaDcEntity(CoordinatorEntity):
    """Base for every ELWA-DC entity; binds it to the config entry's device."""

    _attr_has_entity_name = True

    def __init__(self, coordinator: ElwaDcCoordinator, key: str) -> None:
        """Initialize the entity with a stable unique id and device link."""
        super().__init__(coordinator)
        entry = coordinator.config_entry
        self._attr_unique_id = f"{entry.entry_id}-{key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name=entry.title,
            model=DEVICE_MODEL,
            configuration_url=coordinator.api.url,
        )