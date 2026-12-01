"""Tests for Victron Modbus sensor platform."""

from __future__ import annotations

from unittest.mock import AsyncMock

import pytest

from aiovictron import VictronData

from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr, entity_registry as er

from custom_components.victron_modbus.const import DOMAIN
from custom_components.victron_modbus.sensor import (
    ALL_SENSOR_DESCRIPTIONS,
    SOLAR_CHARGER_SENSORS,
    SYSTEM_SENSORS,
    VEBUS_SENSORS,
)

from .conftest import MOCK_VICTRON_DATA


def test_sensor_count():
    """Verify total sensor count (28: 8 system + 8 solar + 12 VE.Bus)."""
    assert len(SYSTEM_SENSORS) == 8
    assert len(SOLAR_CHARGER_SENSORS) == 8
    assert len(VEBUS_SENSORS) == 12
    assert len(ALL_SENSOR_DESCRIPTIONS) == 28


def test_all_sensors_have_unique_keys():
    """Verify all sensor keys are unique."""
    keys = [s.key for s in ALL_SENSOR_DESCRIPTIONS]
    assert len(keys) == len(set(keys))


def test_all_sensors_have_translation_keys():
    """Verify all sensors have translation keys."""
    for sensor in ALL_SENSOR_DESCRIPTIONS:
        assert (
            sensor.translation_key is not None
        ), f"{sensor.key} missing translation_key"


def test_all_sensors_have_device_type():
    """Verify all sensors specify a device_type."""
    valid_types = {"system", "solar_charger", "vebus"}
    for sensor in ALL_SENSOR_DESCRIPTIONS:
        assert (
            sensor.device_type in valid_types
        ), f"{sensor.key} has invalid device_type: {sensor.device_type}"


def test_system_sensor_values():
    """Verify system sensor value_fn returns correct data."""
    data = MOCK_VICTRON_DATA
    for sensor in SYSTEM_SENSORS:
        value = sensor.value_fn(data)
        assert value is not None, f"{sensor.key} returned None"


def test_solar_sensor_values():
    """Verify solar charger sensor value_fn returns correct data."""
    data = MOCK_VICTRON_DATA
    for sensor in SOLAR_CHARGER_SENSORS:
        value = sensor.value_fn(data)
        assert value is not None, f"{sensor.key} returned None"


def test_vebus_sensor_values():
    """Verify VE.Bus sensor value_fn returns correct data."""
    data = MOCK_VICTRON_DATA
    for sensor in VEBUS_SENSORS:
        value = sensor.value_fn(data)
        assert value is not None, f"{sensor.key} returned None"


def test_sensors_return_none_when_device_missing():
    """Verify sensors return None when their device is not in data."""
    empty_data = VictronData()
    for sensor in ALL_SENSOR_DESCRIPTIONS:
        value = sensor.value_fn(empty_data)
        assert value is None, f"{sensor.key} should be None when device missing"


def test_specific_system_values():
    """Verify specific system sensor values match mock data."""
    data = MOCK_VICTRON_DATA
    value_map = {s.key: s.value_fn(data) for s in SYSTEM_SENSORS}
    assert value_map["system_battery_voltage"] == 26.5
    assert value_map["system_battery_soc"] == 78
    assert value_map["system_pv_power"] == 350
    assert value_map["system_grid_power_l1"] == 0
    assert value_map["system_ac_consumption_l1"] == 120


def test_specific_solar_values():
    """Verify specific solar charger sensor values match mock data."""
    data = MOCK_VICTRON_DATA
    value_map = {s.key: s.value_fn(data) for s in SOLAR_CHARGER_SENSORS}
    assert value_map["solar_pv_voltage"] == 38.5
    assert value_map["solar_yield_today"] == 1.8
    assert value_map["solar_max_charge_power_today"] == 420


def test_specific_vebus_values():
    """Verify specific VE.Bus sensor values match mock data."""
    data = MOCK_VICTRON_DATA
    value_map = {s.key: s.value_fn(data) for s in VEBUS_SENSORS}
    assert value_map["vebus_ac_input_voltage"] == 240.1
    assert value_map["vebus_battery_soc"] == 78.0
    assert value_map["vebus_battery_voltage"] == 26.5
    assert value_map["vebus_state"] == 9


async def test_sensor_entities_created(
    hass: HomeAssistant,
    mock_victron_client: AsyncMock,
    mock_config_entry,
) -> None:
    """Test that all 28 sensor entities are created."""
    await hass.config_entries.async_setup(mock_config_entry.entry_id)
    await hass.async_block_till_done()

    entity_reg = er.async_get(hass)
    entities = er.async_entries_for_config_entry(
        entity_reg, mock_config_entry.entry_id
    )

    assert len(entities) == 28


async def test_device_registry_hierarchy(
    hass: HomeAssistant,
    mock_victron_client: AsyncMock,
    mock_config_entry,
    caplog: pytest.LogCaptureFixture,
) -> None:
    """Test that 3 devices are created with parent/child hierarchy."""
    await hass.config_entries.async_setup(mock_config_entry.entry_id)
    await hass.async_block_till_done()

    # Linking by identifier (`via_device`) stops working in HA 2027.8.
    assert "deprecated `via_device`" not in caplog.text

    device_reg = dr.async_get(hass)
    devices = dr.async_entries_for_config_entry(
        device_reg, mock_config_entry.entry_id
    )

    assert len(devices) == 3

    device_names = {d.name for d in devices}
    assert "Victron System" in device_names
    assert "MPPT Solar Charger" in device_names
    assert "VE.Bus Inverter" in device_names

    # Check parent/child: system is parent, others link to it
    system_device = next(d for d in devices if d.name == "Victron System")
    child_devices = [d for d in devices if d.name != "Victron System"]
    for child in child_devices:
        assert child.via_device_id == system_device.id


async def test_sensor_state_values(
    hass: HomeAssistant,
    mock_victron_client: AsyncMock,
    mock_config_entry,
) -> None:
    """Test that sensor states have correct values after setup."""
    await hass.config_entries.async_setup(mock_config_entry.entry_id)
    await hass.async_block_till_done()

    # Check a system sensor
    entity_reg = er.async_get(hass)
    entities = er.async_entries_for_config_entry(
        entity_reg, mock_config_entry.entry_id
    )

    # Find the battery SOC sensor
    soc_entities = [e for e in entities if "battery_soc" in e.entity_id and "system" in e.unique_id]
    assert len(soc_entities) >= 1

    state = hass.states.get(soc_entities[0].entity_id)
    assert state is not None
    assert state.state != "unavailable"


async def test_sensor_device_class(
    hass: HomeAssistant,
    mock_victron_client: AsyncMock,
    mock_config_entry,
) -> None:
    """Test that sensors have correct device classes."""
    from homeassistant.components.sensor import SensorDeviceClass

    voltage_sensors = [
        s for s in ALL_SENSOR_DESCRIPTIONS if "voltage" in s.key
    ]
    for sensor in voltage_sensors:
        assert sensor.device_class == SensorDeviceClass.VOLTAGE

    current_sensors = [
        s for s in ALL_SENSOR_DESCRIPTIONS if "current" in s.key
    ]
    for sensor in current_sensors:
        assert sensor.device_class == SensorDeviceClass.CURRENT

    power_sensors = [
        s
        for s in ALL_SENSOR_DESCRIPTIONS
        if "power" in s.key and "max" not in s.key
    ]
    for sensor in power_sensors:
        assert sensor.device_class == SensorDeviceClass.POWER


async def test_unload_entry(
    hass: HomeAssistant,
    mock_victron_client: AsyncMock,
    mock_config_entry,
) -> None:
    """Test that unloading the entry closes the client."""
    await hass.config_entries.async_setup(mock_config_entry.entry_id)
    await hass.async_block_till_done()

    await hass.config_entries.async_unload(mock_config_entry.entry_id)
    await hass.async_block_till_done()

    mock_victron_client.close.assert_awaited()
