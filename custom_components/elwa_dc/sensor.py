"""Sensor platform for the ELWA-DC integration."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import (
    EntityCategory,
    UnitOfElectricCurrent,
    UnitOfElectricPotential,
    UnitOfEnergy,
    UnitOfPower,
    UnitOfTemperature,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .coordinator import ElwaDcCoordinator
from .entity import ElwaDcEntity


@dataclass(frozen=True, kw_only=True)
class ElwaDcSensorEntityDescription(SensorEntityDescription):
    """Sensor description that knows how to read itself from the status dict."""

    value_fn: Callable[[dict[str, Any]], Any]


def _field(name: str) -> Callable[[dict[str, Any]], Any]:
    """Return a value_fn that reads ``name`` straight from the status dict."""
    return lambda data: data.get(name)


def _solar_power_watts(data: dict[str, Any]) -> float | None:
    """The daemon reports solar power in kW; present it in watts."""
    value = data.get("solarleistung")
    return None if value is None else value * 1000


SENSORS: tuple[ElwaDcSensorEntityDescription, ...] = (
    # --- Wasser ---
    ElwaDcSensorEntityDescription(
        key="wassertemp",
        name="Wassertemperatur",
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=_field("wassertemp"),
    ),
    ElwaDcSensorEntityDescription(
        key="wassertemp_min",
        name="Wassertemperatur minimum",
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=_field("wassertemp_min"),
    ),
    ElwaDcSensorEntityDescription(
        key="wassertemp_max",
        name="Wassertemperatur maximum",
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=_field("wassertemp_max"),
    ),
    ElwaDcSensorEntityDescription(
        key="solltemp_solar",
        name="Solltemperatur Solar",
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=_field("solltemp_solar"),
    ),
    ElwaDcSensorEntityDescription(
        key="solltemp_netz",
        name="Solltemperatur Netz",
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=_field("solltemp_netz"),
    ),
    ElwaDcSensorEntityDescription(
        key="geraetetemp",
        name="Gerätetemperatur",
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=_field("geraetetemp"),
    ),
    # --- Solar aktuell ---
    ElwaDcSensorEntityDescription(
        key="solarleistung",
        name="Solarleistung",
        device_class=SensorDeviceClass.POWER,
        native_unit_of_measurement=UnitOfPower.WATT,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=_solar_power_watts,
    ),
    ElwaDcSensorEntityDescription(
        key="solarstrom",
        name="Solarstrom",
        native_unit_of_measurement=UnitOfElectricCurrent.AMPERE,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=_field("solarstrom"),
    ),
    ElwaDcSensorEntityDescription(
        key="solarspannung",
        name="Solarspannung",
        native_unit_of_measurement=UnitOfElectricPotential.VOLT,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=_field("solarspannung"),
    ),
    # --- Historie (im Energy-Dashboard nutzbar) ---
    ElwaDcSensorEntityDescription(
        key="solarenergie_heute",
        name="Solarenergie heute",
        device_class=SensorDeviceClass.ENERGY,
        native_unit_of_measurement=UnitOfEnergy.KILO_WATT_HOUR,
        state_class=SensorStateClass.TOTAL_INCREASING,
        value_fn=_field("solarenergie_heute"),
    ),
    ElwaDcSensorEntityDescription(
        key="solarenergie_gesamt",
        name="Solarenergie gesamt",
        device_class=SensorDeviceClass.ENERGY,
        native_unit_of_measurement=UnitOfEnergy.KILO_WATT_HOUR,
        state_class=SensorStateClass.TOTAL_INCREASING,
        value_fn=_field("solarenergie_gesamt"),
    ),
    ElwaDcSensorEntityDescription(
        key="netzenergie_heute",
        name="Netzenergie heute",
        device_class=SensorDeviceClass.ENERGY,
        native_unit_of_measurement=UnitOfEnergy.KILO_WATT_HOUR,
        state_class=SensorStateClass.TOTAL_INCREASING,
        value_fn=_field("netzenergie_heute"),
    ),
    # --- Zustand / Info ---
    ElwaDcSensorEntityDescription(
        key="iso_messung",
        name="Isolationsmessung",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=_field("iso_messung"),
    ),
    ElwaDcSensorEntityDescription(
        key="betriebstag",
        name="Betriebstage",
        state_class=SensorStateClass.TOTAL_INCREASING,
        value_fn=_field("betriebstag"),
    ),
    ElwaDcSensorEntityDescription(
        key="status",
        name="Status",
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=_field("status"),
    ),
    ElwaDcSensorEntityDescription(
        key="firmware",
        name="Firmware",
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=_field("firmware"),
    ),
    ElwaDcSensorEntityDescription(
        key="seriennummer",
        name="Seriennummer",
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=_field("seriennummer"),
    ),
)


class ElwaDcSensor(ElwaDcEntity, SensorEntity):
    """A single ELWA-DC sensor."""

    entity_description: ElwaDcSensorEntityDescription

    def __init__(
        self,
        coordinator: ElwaDcCoordinator,
        description: ElwaDcSensorEntityDescription,
    ) -> None:
        """Initialize the sensor from its description."""
        super().__init__(coordinator, description.key)
        self.entity_description = description

    @property
    def native_value(self) -> Any:
        """Return this sensor's value from the latest status."""
        if self.coordinator.data is None:
            return None
        return self.entity_description.value_fn(self.coordinator.data)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the ELWA-DC sensors."""
    coordinator: ElwaDcCoordinator = entry.runtime_data
    async_add_entities(
        ElwaDcSensor(coordinator, description) for description in SENSORS
    )