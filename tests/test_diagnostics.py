"""Tests for Victron Modbus diagnostics."""

from __future__ import annotations

from unittest.mock import AsyncMock

from homeassistant.core import HomeAssistant

from custom_components.victron_modbus.const import CONF_HOST, CONF_PORT, DOMAIN
from custom_components.victron_modbus.diagnostics import (
    async_get_config_entry_diagnostics,
)

from .conftest import MOCK_CONFIG_DATA, MOCK_HOST


async def test_diagnostics(
    hass: HomeAssistant,
    mock_victron_client: AsyncMock,
    mock_config_entry,
) -> None:
    """Test diagnostics returns expected structure."""
    await hass.config_entries.async_setup(mock_config_entry.entry_id)
    await hass.async_block_till_done()

    diagnostics = await async_get_config_entry_diagnostics(hass, mock_config_entry)

    assert "config_entry" in diagnostics
    assert "discovered_devices" in diagnostics
    assert "sensor_data" in diagnostics

    assert diagnostics["config_entry"][CONF_HOST] == MOCK_HOST
    assert len(diagnostics["discovered_devices"]) == 3

    sensor_data = diagnostics["sensor_data"]
    assert "system" in sensor_data
    assert "solar_charger" in sensor_data
    assert "vebus" in sensor_data

    assert sensor_data["system"]["battery_voltage"] == 26.5
    assert sensor_data["solar_charger"]["pv_power"] == 350
    assert sensor_data["vebus"]["ac_input_voltage"] == 240.1
