"""The Victron Modbus TCP integration."""

from __future__ import annotations

import logging

from aiovictron import VictronClient, VictronError

from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryNotReady

from .const import CONF_HOST, CONF_PORT, DEFAULT_PORT
from .coordinator import (
    VictronModbusConfigEntry,
    VictronModbusCoordinator,
    VictronModbusRuntimeData,
)

_LOGGER = logging.getLogger(__name__)

PLATFORMS: list[Platform] = [Platform.SENSOR]


async def async_setup_entry(
    hass: HomeAssistant, entry: VictronModbusConfigEntry
) -> bool:
    """Set up Victron Modbus from a config entry."""
    client = VictronClient(
        host=entry.data[CONF_HOST],
        port=entry.data.get(CONF_PORT, DEFAULT_PORT),
    )

    try:
        await client.connect()
        devices = await client.discover_devices()
    except VictronError as err:
        await client.close()
        raise ConfigEntryNotReady(
            f"Cannot connect to Victron at {entry.data[CONF_HOST]}"
        ) from err

    if not devices:
        await client.close()
        raise ConfigEntryNotReady("No Victron devices discovered")

    coordinator = VictronModbusCoordinator(hass, entry, client)
    await coordinator.async_config_entry_first_refresh()

    entry.runtime_data = VictronModbusRuntimeData(
        coordinator=coordinator,
        devices=devices,
    )

    entry.async_on_unload(entry.add_update_listener(_async_options_updated))
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def _async_options_updated(
    hass: HomeAssistant, entry: VictronModbusConfigEntry
) -> None:
    """Reload integration when options are updated."""
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(
    hass: HomeAssistant, entry: VictronModbusConfigEntry
) -> bool:
    """Unload a config entry."""
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok:
        await entry.runtime_data.coordinator.client.close()
    return unload_ok
