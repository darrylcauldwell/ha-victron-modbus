"""Diagnostics support for Victron Modbus."""

from __future__ import annotations

from dataclasses import asdict
from typing import Any

from homeassistant.core import HomeAssistant

from .coordinator import VictronModbusConfigEntry


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: VictronModbusConfigEntry
) -> dict[str, Any]:
    """Return diagnostics for a config entry."""
    runtime_data = entry.runtime_data
    coordinator = runtime_data.coordinator

    sensor_data: dict[str, Any] = {}
    if coordinator.data is not None:
        sensor_data = asdict(coordinator.data)

    devices_data = [asdict(d) for d in runtime_data.devices]

    return {
        "config_entry": dict(entry.data),
        "discovered_devices": devices_data,
        "sensor_data": sensor_data,
    }
