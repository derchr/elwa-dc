"""Binary sensor platform for the ELWA-DC integration."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from homeassistant.components.binary_sensor import (
    BinarySensorEntity,
    BinarySensorEntityDescription,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .coordinator import ElwaDcCoordinator
from .entity import ElwaDcEntity


@dataclass(frozen=True, kw_only=True)
class ElwaDcBinarySensorEntityDescription(BinarySensorEntityDescription):
    """Binary sensor description that reads itself from the status dict."""

    value_fn: Callable[[dict[str, Any]], bool | None]


BINARY_SENSORS: tuple[ElwaDcBinarySensorEntityDescription, ...] = (
    ElwaDcBinarySensorEntityDescription(
        key="dc_trenner",
        name="DC-Trenner",
        value_fn=lambda data: data.get("dc_trenner"),
    ),
    ElwaDcBinarySensorEntityDescription(
        key="dc_relais",
        name="DC-Relais",
        value_fn=lambda data: data.get("dc_relais"),
    ),
    ElwaDcBinarySensorEntityDescription(
        key="ac_relais",
        name="AC-Relais",
        value_fn=lambda data: data.get("ac_relais"),
    ),
)


class ElwaDcBinarySensor(ElwaDcEntity, BinarySensorEntity):
    """A single ELWA-DC binary sensor (relay / disconnector state)."""

    entity_description: ElwaDcBinarySensorEntityDescription

    def __init__(
        self,
        coordinator: ElwaDcCoordinator,
        description: ElwaDcBinarySensorEntityDescription,
    ) -> None:
        """Initialize the binary sensor from its description."""
        super().__init__(coordinator, description.key)
        self.entity_description = description

    @property
    def is_on(self) -> bool | None:
        """Return whether the relay/disconnector is currently active."""
        if self.coordinator.data is None:
            return None
        return self.entity_description.value_fn(self.coordinator.data)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the ELWA-DC binary sensors."""
    coordinator: ElwaDcCoordinator = entry.runtime_data
    async_add_entities(
        ElwaDcBinarySensor(coordinator, description)
        for description in BINARY_SENSORS
    )