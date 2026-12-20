"""Status sensor for the iCSee P2P Bridge."""
from __future__ import annotations

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    coordinator = hass.data[DOMAIN][entry.entry_id]["coordinator"]
    async_add_entities([IcseeBridgeStatusSensor(entry, coordinator)])


class IcseeBridgeStatusSensor(CoordinatorEntity, SensorEntity):
    """Expose idle/streaming state without starting video."""

    _attr_name = "iCSee P2P Status"
    _attr_icon = "mdi:video-wireless"
    _attr_device_class = SensorDeviceClass.ENUM
    _attr_options = ["idle", "starting", "streaming"]

    def __init__(self, entry: ConfigEntry, coordinator) -> None:
        super().__init__(coordinator)
        self._device_identifier = entry.unique_id
        self._attr_unique_id = f"{entry.unique_id}_status"

    @property
    def device_info(self) -> DeviceInfo:
        return DeviceInfo(
            identifiers={(DOMAIN, self._device_identifier)},
            name="iCSee X6C-WEQ",
            manufacturer="iCSee / XM",
            model="X6C-WEQ via P2P Bridge",
        )

    @property
    def native_value(self) -> str | None:
        if not self.coordinator.data:
            return None
        return self.coordinator.data.get("status")

    @property
    def extra_state_attributes(self) -> dict:
        if not self.coordinator.data:
            return {}
        return {
            "output_fps": self.coordinator.data.get("output_fps"),
            "width": self.coordinator.data.get("width"),
            "height": self.coordinator.data.get("height"),
        }
