"""HTTP client for the local bridge."""
from __future__ import annotations

import asyncio
from urllib.parse import quote
from typing import Any

from aiohttp import ClientError, ClientTimeout
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from yarl import URL


class BridgeApiError(Exception):
    """Bridge API error."""


class BridgeApiClient:
    """Read-only bridge client; health requests never start video."""

    def __init__(
        self, hass: HomeAssistant, host: str, port: int, api_token: str
    ) -> None:
        self._session = async_get_clientsession(hass)
        self.base_url = str(URL.build(scheme="http", host=host, port=port))
        self._protected_url = f"{self.base_url}/{quote(api_token, safe='')}"

    @property
    def hls_url(self) -> str:
        return f"{self._protected_url}/index.m3u8"

    async def async_get_status(self) -> dict[str, Any]:
        """Get bridge health."""
        try:
            async with self._session.get(
                f"{self._protected_url}/health",
                timeout=ClientTimeout(total=5),
            ) as response:
                if response.status != 200:
                    raise BridgeApiError(f"HTTP {response.status}")
                payload = await response.json(content_type=None)
        except (ClientError, asyncio.TimeoutError, ValueError) as err:
            # Do not echo request URLs: the URL path contains the bearer token.
            raise BridgeApiError(type(err).__name__) from err
        if not isinstance(payload, dict) or payload.get("ok") is not True:
            raise BridgeApiError("Invalid health response")
        return payload
