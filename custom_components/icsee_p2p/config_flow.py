"""Config flow for the iCSee P2P Bridge."""
from __future__ import annotations

import re

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.const import CONF_HOST, CONF_PORT
from homeassistant.helpers.selector import TextSelector, TextSelectorConfig, TextSelectorType

from .api import BridgeApiClient, BridgeApiError
from .const import CONF_API_TOKEN, DEFAULT_HOST, DEFAULT_PORT, DOMAIN


class IcseeP2PConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Configure a local bridge connection."""

    VERSION = 1

    async def async_step_user(self, user_input: dict | None = None):
        errors: dict[str, str] = {}
        if user_input is not None:
            host = str(user_input[CONF_HOST]).strip()
            port = int(user_input[CONF_PORT])
            api_token = str(user_input[CONF_API_TOKEN]).strip()
            if not re.fullmatch(r"[A-Za-z0-9_-]{32,128}", api_token):
                errors["base"] = "invalid_token"
            elif not host or "://" in host or "/" in host:
                errors["base"] = "cannot_connect"
            else:
                try:
                    await BridgeApiClient(
                        self.hass, host, port, api_token
                    ).async_get_status()
                except (BridgeApiError, ValueError):
                    errors["base"] = "cannot_connect"
                else:
                    await self.async_set_unique_id(f"{host}:{port}")
                    self._abort_if_unique_id_configured()
                    return self.async_create_entry(
                        title="iCSee P2P Bridge",
                        data={
                            CONF_HOST: host,
                            CONF_PORT: port,
                            CONF_API_TOKEN: api_token,
                        },
                    )

        schema = vol.Schema({
            vol.Required(CONF_HOST, default=DEFAULT_HOST): str,
            vol.Required(CONF_PORT, default=DEFAULT_PORT):
                vol.All(vol.Coerce(int), vol.Range(min=1, max=65535)),
            vol.Required(CONF_API_TOKEN): TextSelector(
                TextSelectorConfig(type=TextSelectorType.PASSWORD)
            ),
        })
        return self.async_show_form(
            step_id="user",
            data_schema=schema,
            errors=errors,
        )
