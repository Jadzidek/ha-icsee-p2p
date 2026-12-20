"""Camera platform for iCSee P2P."""
from __future__ import annotations

from homeassistant.components.camera import Camera, CameraEntityFeature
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
    data = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([IcseeP2PCamera(entry, data["client"], data["coordinator"])])


class IcseeP2PCamera(CoordinatorEntity, Camera):
    """HLS camera entity backed by the local bridge."""

    _attr_brand = "iCSee / XM"
    _attr_model = "X6C-WEQ"
    _attr_name = "iCSee X6C-WEQ"
    _attr_icon = "mdi:cctv"
    _attr_supported_features = CameraEntityFeature.STREAM

    def __init__(self, entry: ConfigEntry, client, coordinator) -> None:
        # CoordinatorEntity and Camera both derive from Entity, but their
        # constructors are not cooperative. Initialize both branches explicitly
        # so Camera creates its stream, token and WebRTC state.
        CoordinatorEntity.__init__(self, coordinator)
        Camera.__init__(self)
        self._client = client
        self._device_identifier = entry.unique_id
        self._attr_unique_id = f"{entry.unique_id}_camera"

    @property
    def device_info(self) -> DeviceInfo:
        return DeviceInfo(
            identifiers={(DOMAIN, self._device_identifier)},
            name="iCSee X6C-WEQ",
            manufacturer="iCSee / XM",
            model="X6C-WEQ via P2P Bridge",
        )

    @property
    def is_streaming(self) -> bool:
        return bool(
            self.coordinator.data
            and self.coordinator.data.get("status") == "streaming"
        )

    async def stream_source(self) -> str:
        """Return the HLS source for Home Assistant Stream."""
        return self._client.hls_url

    async def async_camera_image(
        self, width: int | None = None, height: int | None = None
    ) -> bytes | None:
        """Avoid still-image polling, which would unnecessarily start LTE video."""
        return None
