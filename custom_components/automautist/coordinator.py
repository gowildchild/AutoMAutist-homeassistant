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
