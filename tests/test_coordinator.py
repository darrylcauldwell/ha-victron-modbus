"""Tests for Victron Modbus coordinator."""

from __future__ import annotations

from unittest.mock import AsyncMock

import pytest

from aiovictron import (
    VictronConnectionError,
    VictronModbusError,
    VictronNoDevicesError,
    VictronTimeoutError,
)

from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import UpdateFailed

from custom_components.victron_modbus.const import DOMAIN

from .conftest import MOCK_VICTRON_DATA


async def test_coordinator_first_refresh(
    hass: HomeAssistant,
    mock_victron_client: AsyncMock,
    mock_config_entry,
) -> None:
    """Test that the coordinator performs initial data fetch."""
    await hass.config_entries.async_setup(mock_config_entry.entry_id)
    await hass.async_block_till_done()

    mock_victron_client.get_data.assert_awaited()
    assert mock_config_entry.runtime_data.coordinator.data is not None


async def test_coordinator_reconnects_on_disconnect(
    hass: HomeAssistant,
    mock_victron_client: AsyncMock,
    mock_config_entry,
) -> None:
    """Test that coordinator reconnects when client disconnects."""
    mock_victron_client.connected = False

    await hass.config_entries.async_setup(mock_config_entry.entry_id)
    await hass.async_block_till_done()

    # The coordinator should have called connect() for reconnection
    mock_victron_client.connect.assert_awaited()


async def test_coordinator_connection_error_raises_update_failed(
    hass: HomeAssistant,
    mock_victron_client: AsyncMock,
    mock_config_entry,
) -> None:
    """Test that connection errors during update raise UpdateFailed."""
    await hass.config_entries.async_setup(mock_config_entry.entry_id)
    await hass.async_block_till_done()

    # Simulate connection error on next poll
    mock_victron_client.get_data.side_effect = VictronConnectionError("Lost connection")

    coordinator = mock_config_entry.runtime_data.coordinator
    with pytest.raises(UpdateFailed):
        await coordinator._async_update_data()


async def test_coordinator_timeout_raises_update_failed(
    hass: HomeAssistant,
    mock_victron_client: AsyncMock,
    mock_config_entry,
) -> None:
    """Test that timeout errors during update raise UpdateFailed."""
    await hass.config_entries.async_setup(mock_config_entry.entry_id)
    await hass.async_block_till_done()

    mock_victron_client.get_data.side_effect = VictronTimeoutError("Timeout")

    coordinator = mock_config_entry.runtime_data.coordinator
    with pytest.raises(UpdateFailed):
        await coordinator._async_update_data()


async def test_coordinator_no_devices_raises_update_failed(
    hass: HomeAssistant,
    mock_victron_client: AsyncMock,
    mock_config_entry,
) -> None:
    """Test that no-devices errors during update raise UpdateFailed."""
    await hass.config_entries.async_setup(mock_config_entry.entry_id)
    await hass.async_block_till_done()

    mock_victron_client.get_data.side_effect = VictronNoDevicesError("No devices")

    coordinator = mock_config_entry.runtime_data.coordinator
    with pytest.raises(UpdateFailed):
        await coordinator._async_update_data()


async def test_coordinator_modbus_error_raises_update_failed(
    hass: HomeAssistant,
    mock_victron_client: AsyncMock,
    mock_config_entry,
) -> None:
    """Test that Modbus protocol errors during update raise UpdateFailed."""
    await hass.config_entries.async_setup(mock_config_entry.entry_id)
    await hass.async_block_till_done()

    mock_victron_client.get_data.side_effect = VictronModbusError("CRC error")

    coordinator = mock_config_entry.runtime_data.coordinator
    with pytest.raises(UpdateFailed):
        await coordinator._async_update_data()


async def test_coordinator_stores_discovered_devices(
    hass: HomeAssistant,
    mock_victron_client: AsyncMock,
    mock_config_entry,
) -> None:
    """Test that coordinator stores discovered device identities."""
    await hass.config_entries.async_setup(mock_config_entry.entry_id)
    await hass.async_block_till_done()

    coordinator = mock_config_entry.runtime_data.coordinator
    assert len(coordinator.devices) == 3
    assert coordinator.devices[0].device_type == "system"
