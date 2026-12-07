from __future__ import annotations

from typing import Any

from homeassistant.components.sensor import SensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import AutoMAutistCoordinator


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    coordinator: AutoMAutistCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([
        AutoMAutistActiveAlertsSensor(coordinator, entry),
        AutoMAutistAssistCardSensor(coordinator, entry),
        AutoMAutistServerStatusSensor(coordinator, entry),
    ])


class AutoMAutistBaseSensor(CoordinatorEntity[AutoMAutistCoordinator], SensorEntity):
    _attr_has_entity_name = True

    def __init__(self, coordinator: AutoMAutistCoordinator, entry: ConfigEntry, key: str, name: str) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{entry.entry_id}_{key}"
        self._attr_name = name


class AutoMAutistActiveAlertsSensor(AutoMAutistBaseSensor):
    _attr_icon = "mdi:bell-ring-outline"

    def __init__(self, coordinator: AutoMAutistCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator, entry, "active_alerts", "Active Task Alerts")

    @property
    def native_value(self) -> int:
        return len((self.coordinator.data or {}).get("active_alerts", []))

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        return {"alerts": (self.coordinator.data or {}).get("active_alerts", [])}


class AutoMAutistAssistCardSensor(AutoMAutistBaseSensor):
    _attr_icon = "mdi:card-account-details-outline"

    def __init__(self, coordinator: AutoMAutistCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator, entry, "assist_card", "Communication Assist Card")

    @property
    def native_value(self) -> str:
        card = (self.coordinator.data or {}).get("assist_card") or {}
        return str(card.get("active_profile") or card.get("mental_state") or "ready")

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        return {"card": (self.coordinator.data or {}).get("assist_card") or {}}


class AutoMAutistServerStatusSensor(AutoMAutistBaseSensor):
    _attr_icon = "mdi:server-network"

    def __init__(self, coordinator: AutoMAutistCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator, entry, "server_status", "REST Server Status")

    @property
    def native_value(self) -> str:
        disc = (self.coordinator.data or {}).get("discovery") or {}
        return str(disc.get("version", "online"))

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        return (self.coordinator.data or {}).get("discovery") or {}
