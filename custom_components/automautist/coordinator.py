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

import logging
from typing import Any
import aiohttp

from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import DEFAULT_SCAN_INTERVAL, DOMAIN

_LOGGER = logging.getLogger(__name__)


class AutoMAutistCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    def __init__(self, hass: HomeAssistant, host: str, port: int, token: str = "") -> None:
        super().__init__(
            hass,
            _LOGGER,
            name=f"{DOMAIN}_{host}",
            update_interval=DEFAULT_SCAN_INTERVAL,
        )
        self.base_url = f"http://{host}:{port}"
        self.token = token

    def _headers(self) -> dict[str, str]:
        headers = {"Content-Type": "application/json"}
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        return headers

    async def _async_update_data(self) -> dict[str, Any]:
        session = async_get_clientsession(self.hass)
        try:
            async with session.get(
                f"{self.base_url}/api/discovery/",
                headers=self._headers(),
                timeout=aiohttp.ClientTimeout(total=8),
            ) as disc_resp:
                disc_resp.raise_for_status()
                discovery = await disc_resp.json()

            async with session.get(
                f"{self.base_url}/api/tasks/active/",
                headers=self._headers(),
                timeout=aiohttp.ClientTimeout(total=8),
            ) as active_resp:
                active_data = await active_resp.json() if active_resp.status == 200 else {"alerts": []}

            async with session.get(
                f"{self.base_url}/assist/card/export/",
                headers=self._headers(),
                timeout=aiohttp.ClientTimeout(total=8),
            ) as card_resp:
                card_data = await card_resp.json() if card_resp.status == 200 else {}

            return {
                "discovery": discovery,
                "active_alerts": active_data.get("alerts", []),
                "assist_card": card_data,
            }
        except Exception as err:
            raise UpdateFailed(f"Error communicating with AutoMAutist REST: {err}") from err

    async def async_post(self, path: str, payload: dict[str, Any] | None = None) -> dict[str, Any]:
        session = async_get_clientsession(self.hass)
        async with session.post(
            f"{self.base_url}{path}",
            json=payload or {},
            headers=self._headers(),
            timeout=aiohttp.ClientTimeout(total=10),
        ) as resp:
            return await resp.json()
