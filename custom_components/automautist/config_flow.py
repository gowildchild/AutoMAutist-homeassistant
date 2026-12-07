#################### ########### ######## ####### ####### ###### ## * ..
####### AutoMAutist - Digital Autism Assistant, Coach and Caretaker       d..
######       .                                                        *  d8..
##### e            d8 *            e    e  .   e        +   8   ,e  d8   d8 *
#### d8b   88__88_d88__ e88~-_    d8b  d8b    d8b__ 88 ____d8____"_d88 __d8__
### /Y88b  88  88 888  d888   i  d888bdY88b  /Y8b   88  88 88   88 C8    88 .
## /  Y88b 88  88 888  8888   | / Y88Y Y888b/  Y8b  88  88 88   88 Y8b   88 *
# /____Y88b88  88 888  Y888   '/   YY   Y8b/____Y8b 88  88 88   88  88D  88 .
#/      Y88"8_-88 "88_/ "88_-~/      *   Y/8b    \Yb"8_-88 "8_/ 8\_8P   "8_/
#        \        +          /           /.......
#
#        +                       https://github.com/gowildchild/AutoMAutist
#               Copyright (c)2009-2026 by Gunther Voet, All Rights Reserved
############################################################## #  #   #  *  .
# Released under strict Non-Commercial Open-Source License Terms.
from __future__ import annotations
from typing import Any
import aiohttp
import voluptuous as vol
from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.const import CONF_HOST, CONF_PORT
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.service_info.hassio import HassioServiceInfo
from homeassistant.helpers.service_info.zeroconf import ZeroconfServiceInfo

from .const import CONF_TOKEN, DEFAULT_PORT, DOMAIN


async def _validate_server(hass, host: str, port: int) -> dict[str, Any]:
    session = async_get_clientsession(hass)
    url = f"http://{host}:{port}/api/discovery/"
    async with session.get(url, timeout=aiohttp.ClientTimeout(total=8)) as resp:
        resp.raise_for_status()
        data = await resp.json()
        if data.get("service") != "automautist":
            raise ValueError("Unexpected discovery payload")
        return data


class AutoMAutistConfigFlow(ConfigFlow, domain=DOMAIN):
    VERSION = 1

    def __init__(self) -> None:
        self._discovered: dict[str, Any] = {}

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        errors: dict[str, str] = {}
        if user_input is not None:
            host = user_input[CONF_HOST].strip()
            port = int(user_input.get(CONF_PORT, DEFAULT_PORT))
            token = user_input.get(CONF_TOKEN, "").strip()
            try:
                info = await _validate_server(self.hass, host, port)
                await self.async_set_unique_id(f"automautist_{info.get('addon_slug', host)}_{port}")
                self._abort_if_unique_id_configured()
                return self.async_create_entry(
                    title=f"{info.get('name', 'AutoMAutist REST')} ({host})",
                    data={CONF_HOST: host, CONF_PORT: port, CONF_TOKEN: token},
                )
            except Exception:
                errors["base"] = "cannot_connect"

        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema({
                vol.Required(CONF_HOST, default="homeassistant.local"): str,
                vol.Required(CONF_PORT, default=DEFAULT_PORT): int,
                vol.Optional(CONF_TOKEN, default=""): str,
            }),
            errors=errors,
        )

    async def async_step_hassio(self, discovery_info: HassioServiceInfo) -> ConfigFlowResult:
        cfg = discovery_info.config
        host = cfg.get("host", "127.0.0.1")
        port = int(cfg.get("port", DEFAULT_PORT))
        slug = cfg.get("addon_slug", "automautist_rest")

        await self.async_set_unique_id(f"automautist_{slug}_{port}")
        self._abort_if_unique_id_configured(updates={CONF_HOST: host, CONF_PORT: port})

        self._discovered = {
            "host": host,
            "port": port,
            "name": "AutoMAutist REST Add-on",
            "version": cfg.get("version", "unknown"),
        }
        return await self.async_step_discovery_confirm()

    async def async_step_zeroconf(self, discovery_info: ZeroconfServiceInfo) -> ConfigFlowResult:
        host = str(discovery_info.host)
        port = int(discovery_info.port or DEFAULT_PORT)
        props = discovery_info.properties or {}

        await self.async_set_unique_id(f"automautist_mdns_{host}_{port}")
        self._abort_if_unique_id_configured(updates={CONF_HOST: host, CONF_PORT: port})

        self._discovered = {
            "host": host,
            "port": port,
            "name": discovery_info.name.split(".")[0],
            "version": props.get("version", "unknown"),
        }
        return await self.async_step_discovery_confirm()

    async def async_step_discovery_confirm(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if user_input is not None:
            host = self._discovered["host"]
            port = self._discovered["port"]
            token = user_input.get(CONF_TOKEN, "").strip()
            return self.async_create_entry(
                title=f"{self._discovered['name']} ({host})",
                data={CONF_HOST: host, CONF_PORT: port, CONF_TOKEN: token},
            )

        return self.async_show_form(
            step_id="discovery_confirm",
            description_placeholders={
                "name": str(self._discovered.get("name", "AutoMAutist REST")),
                "host": str(self._discovered.get("host", "")),
                "port": str(self._discovered.get("port", DEFAULT_PORT)),
                "version": str(self._discovered.get("version", "")),
            },
            data_schema=vol.Schema({vol.Optional(CONF_TOKEN, default=""): str}),
        )
