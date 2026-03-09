"""Test fixtures for Victron Modbus tests."""

from __future__ import annotations

from unittest.mock import AsyncMock, patch

import pytest

from aiovictron import (
    DeviceIdentity,
    SolarChargerData,
    SystemData,
    VEBusData,
    VictronData,
)

from homeassistant.core import HomeAssistant

from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.victron_modbus.const import (
    CONF_HOST,
    CONF_PORT,
    DEFAULT_PORT,
    DOMAIN,
)

MOCK_HOST = "192.168.1.153"

MOCK_DEVICES = (
    DeviceIdentity(unit_id=100, device_type="system", product_name="Victron System"),
    DeviceIdentity(
        unit_id=223,
        device_type="solar_charger",
        product_name="Victron MPPT Solar Charger",
    ),
    DeviceIdentity(
        unit_id=227, device_type="vebus", product_name="Victron VE.Bus Inverter"
    ),
)

MOCK_SYSTEM_DATA = SystemData(
    battery_voltage=26.5,
    battery_current=-3.2,
    battery_power=-85,
    battery_soc=78,
    battery_state=4,
    pv_power=350,
    grid_power_l1=0,
    ac_consumption_l1=120,
)

MOCK_SOLAR_DATA = SolarChargerData(
    charger_state=3,
    pv_voltage=38.5,
    pv_current=9.1,
    pv_power=350,
    yield_today=1.8,
    max_charge_power_today=420,
    battery_voltage=26.8,
    battery_current=12.5,
)

MOCK_VEBUS_DATA = VEBusData(
    ac_input_voltage=240.1,
    ac_input_current=2.5,
    ac_input_frequency=50.01,
    ac_input_power=600,
    ac_output_voltage=240.0,
    ac_output_current=3.1,
    ac_output_frequency=50.00,
    ac_output_power=744,
    vebus_state=9,
    battery_voltage=26.5,
    battery_current=-8.0,
    battery_temperature=22.5,
    battery_soc=78.0,
    dc_power=-200,
)

MOCK_VICTRON_DATA = VictronData(
    system=MOCK_SYSTEM_DATA,
    solar_charger=MOCK_SOLAR_DATA,
    vebus=MOCK_VEBUS_DATA,
    discovered_devices=MOCK_DEVICES,
)

MOCK_CONFIG_DATA = {
    CONF_HOST: MOCK_HOST,
    CONF_PORT: DEFAULT_PORT,
}


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(enable_custom_integrations):
    """Enable custom integrations for all tests."""
    yield


@pytest.fixture
def mock_victron_client():
    """Create a mock VictronClient patched in both config_flow and __init__."""
    with patch(
        "custom_components.victron_modbus.config_flow.VictronClient"
    ) as mock_flow_cls, patch(
        "custom_components.victron_modbus.VictronClient"
    ) as mock_init_cls:
        client = AsyncMock()
        client.connected = True
        client.connect = AsyncMock()
        client.close = AsyncMock()
        client.discover_devices = AsyncMock(return_value=MOCK_DEVICES)
        client.validate_connection = AsyncMock(return_value=MOCK_DEVICES)
        client.get_data = AsyncMock(return_value=MOCK_VICTRON_DATA)

        mock_flow_cls.return_value = client
        mock_init_cls.return_value = client
        yield client


@pytest.fixture
def mock_config_entry(hass: HomeAssistant) -> MockConfigEntry:
    """Create a mock config entry and add it to hass."""
    entry = MockConfigEntry(
        domain=DOMAIN,
        title=f"Victron ({MOCK_HOST})",
        data=MOCK_CONFIG_DATA,
        unique_id=f"{MOCK_HOST}:{DEFAULT_PORT}",
    )
    entry.add_to_hass(hass)
    return entry
