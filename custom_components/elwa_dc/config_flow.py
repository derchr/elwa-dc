"""Config flow for the ELWA-DC integration."""

from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import ElwaDcApi, ElwaDcApiError
from .const import CONF_URL, DEFAULT_NAME, DEFAULT_URL, DOMAIN


class ElwaDcConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle the ELWA-DC config flow (enter the daemon's URL)."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Ask for the daemon URL and verify it is reachable."""
        errors: dict[str, str] = {}

        if user_input is not None:
            url = user_input[CONF_URL].rstrip("/")
            api = ElwaDcApi(async_get_clientsession(self.hass), url)
            try:
                await api.async_fetch_status()
            except ElwaDcApiError:
                errors["base"] = "cannot_connect"
            else:
                await self.async_set_unique_id(url)
                self._abort_if_unique_id_configured()
                return self.async_create_entry(
                    title=DEFAULT_NAME, data={CONF_URL: url}
                )

        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema(
                {vol.Required(CONF_URL, default=DEFAULT_URL): str}
            ),
            errors=errors,
        )