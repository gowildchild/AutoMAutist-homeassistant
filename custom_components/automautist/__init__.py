from __future__ import annotations

import voluptuous as vol

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_HOST, CONF_PORT, Platform
from homeassistant.core import HomeAssistant, ServiceCall
from homeassistant.helpers import config_validation as cv

from .const import (
    CONF_TOKEN,
    DEFAULT_PORT,
    DOMAIN,
    SERVICE_ACK_RUN,
    SERVICE_SNOOZE_RUN,
    SERVICE_START_TASK,
    SERVICE_SUPERSNOOZE_RUN,
)
from .coordinator import AutoMAutistCoordinator

PLATFORMS: list[Platform] = [Platform.SENSOR]


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    coordinator = AutoMAutistCoordinator(
        hass,
        host=entry.data[CONF_HOST],
        port=int(entry.data.get(CONF_PORT, DEFAULT_PORT)),
        token=entry.data.get(CONF_TOKEN, ""),
    )
    await coordinator.async_config_entry_first_refresh()

    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)

    def _first_coordinator() -> AutoMAutistCoordinator:
        return next(iter(hass.data[DOMAIN].values()))

    if not hass.services.has_service(DOMAIN, SERVICE_START_TASK):
        async def handle_start_task(call: ServiceCall) -> None:
            await _first_coordinator().async_post(
                f"/api/tasks/{call.data['slug']}/start/",
                {"source": "homeassistant"},
            )
            await _first_coordinator().async_request_refresh()

        async def handle_snooze_run(call: ServiceCall) -> None:
            await _first_coordinator().async_post(f"/api/tasks/snooze/{call.data['run_uuid']}/")
            await _first_coordinator().async_request_refresh()

        async def handle_supersnooze_run(call: ServiceCall) -> None:
            payload = {}
            if "minutes" in call.data:
                payload["minutes"] = int(call.data["minutes"])
            await _first_coordinator().async_post(f"/api/tasks/supersnooze/{call.data['run_uuid']}/", payload)
            await _first_coordinator().async_request_refresh()

        async def handle_ack_run(call: ServiceCall) -> None:
            await _first_coordinator().async_post(
                f"/api/tasks/ack/{call.data['run_uuid']}/",
                {"confirmed": True},
            )
            await _first_coordinator().async_request_refresh()

        hass.services.async_register(
            DOMAIN, SERVICE_START_TASK, handle_start_task,
            schema=vol.Schema({vol.Required("slug"): cv.string}),
        )
        hass.services.async_register(
            DOMAIN, SERVICE_SNOOZE_RUN, handle_snooze_run,
            schema=vol.Schema({vol.Required("run_uuid"): cv.string}),
        )
        hass.services.async_register(
            DOMAIN, SERVICE_SUPERSNOOZE_RUN, handle_supersnooze_run,
            schema=vol.Schema({vol.Required("run_uuid"): cv.string, vol.Optional("minutes"): cv.positive_int}),
        )
        hass.services.async_register(
            DOMAIN, SERVICE_ACK_RUN, handle_ack_run,
            schema=vol.Schema({vol.Required("run_uuid"): cv.string}),
        )

    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok:
        hass.data[DOMAIN].pop(entry.entry_id)
    return unload_ok
