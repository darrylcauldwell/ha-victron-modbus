"""Sensor platform for Victron Modbus."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from aiovictron import SystemData, SolarChargerData, VEBusData, VictronData

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.const import (
    PERCENTAGE,
    UnitOfElectricCurrent,
    UnitOfElectricPotential,
    UnitOfEnergy,
    UnitOfFrequency,
    UnitOfPower,
    UnitOfTemperature,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.typing import StateType

from .coordinator import VictronModbusConfigEntry, VictronModbusCoordinator
from .entity import VictronModbusEntity

PARALLEL_UPDATES = 0


@dataclass(frozen=True, kw_only=True)
class VictronSensorDescription(SensorEntityDescription):
    """Describes a Victron sensor entity."""

    value_fn: Callable[[VictronData], StateType]
    device_type: str  # "system", "solar_charger", "vebus"


# --- System sensors (unit 100) ---

SYSTEM_SENSORS: tuple[VictronSensorDescription, ...] = (
    VictronSensorDescription(
        key="system_battery_voltage",
        translation_key="system_battery_voltage",
        native_unit_of_measurement=UnitOfElectricPotential.VOLT,
        device_class=SensorDeviceClass.VOLTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
        device_type="system",
        value_fn=lambda d: d.system.battery_voltage if d.system else None,
    ),
    VictronSensorDescription(
        key="system_battery_current",
        translation_key="system_battery_current",
        native_unit_of_measurement=UnitOfElectricCurrent.AMPERE,
        device_class=SensorDeviceClass.CURRENT,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
        device_type="system",
        value_fn=lambda d: d.system.battery_current if d.system else None,
    ),
    VictronSensorDescription(
        key="system_battery_power",
        translation_key="system_battery_power",
        native_unit_of_measurement=UnitOfPower.WATT,
        device_class=SensorDeviceClass.POWER,
        state_class=SensorStateClass.MEASUREMENT,
        device_type="system",
        value_fn=lambda d: d.system.battery_power if d.system else None,
    ),
    VictronSensorDescription(
        key="system_battery_soc",
        translation_key="system_battery_soc",
        native_unit_of_measurement=PERCENTAGE,
        device_class=SensorDeviceClass.BATTERY,
        state_class=SensorStateClass.MEASUREMENT,
        device_type="system",
        value_fn=lambda d: d.system.battery_soc if d.system else None,
    ),
    VictronSensorDescription(
        key="system_battery_state",
        translation_key="system_battery_state",
        device_type="system",
        value_fn=lambda d: d.system.battery_state if d.system else None,
    ),
    VictronSensorDescription(
        key="system_pv_power",
        translation_key="system_pv_power",
        native_unit_of_measurement=UnitOfPower.WATT,
        device_class=SensorDeviceClass.POWER,
        state_class=SensorStateClass.MEASUREMENT,
        device_type="system",
        value_fn=lambda d: d.system.pv_power if d.system else None,
    ),
    VictronSensorDescription(
        key="system_grid_power_l1",
        translation_key="system_grid_power_l1",
        native_unit_of_measurement=UnitOfPower.WATT,
        device_class=SensorDeviceClass.POWER,
        state_class=SensorStateClass.MEASUREMENT,
        device_type="system",
        value_fn=lambda d: d.system.grid_power_l1 if d.system else None,
    ),
    VictronSensorDescription(
        key="system_ac_consumption_l1",
        translation_key="system_ac_consumption_l1",
        native_unit_of_measurement=UnitOfPower.WATT,
        device_class=SensorDeviceClass.POWER,
        state_class=SensorStateClass.MEASUREMENT,
        device_type="system",
        value_fn=lambda d: d.system.ac_consumption_l1 if d.system else None,
    ),
)

# --- Solar Charger sensors (unit 223) ---

SOLAR_CHARGER_SENSORS: tuple[VictronSensorDescription, ...] = (
    VictronSensorDescription(
        key="solar_charger_state",
        translation_key="solar_charger_state",
        device_type="solar_charger",
        value_fn=lambda d: d.solar_charger.charger_state if d.solar_charger else None,
    ),
    VictronSensorDescription(
        key="solar_pv_voltage",
        translation_key="solar_pv_voltage",
        native_unit_of_measurement=UnitOfElectricPotential.VOLT,
        device_class=SensorDeviceClass.VOLTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
        device_type="solar_charger",
        value_fn=lambda d: d.solar_charger.pv_voltage if d.solar_charger else None,
    ),
    VictronSensorDescription(
        key="solar_pv_current",
        translation_key="solar_pv_current",
        native_unit_of_measurement=UnitOfElectricCurrent.AMPERE,
        device_class=SensorDeviceClass.CURRENT,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
        device_type="solar_charger",
        value_fn=lambda d: d.solar_charger.pv_current if d.solar_charger else None,
    ),
    VictronSensorDescription(
        key="solar_pv_power",
        translation_key="solar_pv_power",
        native_unit_of_measurement=UnitOfPower.WATT,
        device_class=SensorDeviceClass.POWER,
        state_class=SensorStateClass.MEASUREMENT,
        device_type="solar_charger",
        value_fn=lambda d: d.solar_charger.pv_power if d.solar_charger else None,
    ),
    VictronSensorDescription(
        key="solar_yield_today",
        translation_key="solar_yield_today",
        native_unit_of_measurement=UnitOfEnergy.KILO_WATT_HOUR,
        device_class=SensorDeviceClass.ENERGY,
        state_class=SensorStateClass.TOTAL,
        suggested_display_precision=1,
        device_type="solar_charger",
        value_fn=lambda d: d.solar_charger.yield_today if d.solar_charger else None,
    ),
    VictronSensorDescription(
        key="solar_max_charge_power_today",
        translation_key="solar_max_charge_power_today",
        native_unit_of_measurement=UnitOfPower.WATT,
        device_class=SensorDeviceClass.POWER,
        state_class=SensorStateClass.MEASUREMENT,
        device_type="solar_charger",
        value_fn=lambda d: d.solar_charger.max_charge_power_today if d.solar_charger else None,
    ),
    VictronSensorDescription(
        key="solar_battery_voltage",
        translation_key="solar_battery_voltage",
        native_unit_of_measurement=UnitOfElectricPotential.VOLT,
        device_class=SensorDeviceClass.VOLTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=2,
        device_type="solar_charger",
        value_fn=lambda d: d.solar_charger.battery_voltage if d.solar_charger else None,
    ),
    VictronSensorDescription(
        key="solar_battery_current",
        translation_key="solar_battery_current",
        native_unit_of_measurement=UnitOfElectricCurrent.AMPERE,
        device_class=SensorDeviceClass.CURRENT,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
        device_type="solar_charger",
        value_fn=lambda d: d.solar_charger.battery_current if d.solar_charger else None,
    ),
)

# --- VE.Bus sensors (unit 227) ---

VEBUS_SENSORS: tuple[VictronSensorDescription, ...] = (
    VictronSensorDescription(
        key="vebus_ac_input_voltage",
        translation_key="vebus_ac_input_voltage",
        native_unit_of_measurement=UnitOfElectricPotential.VOLT,
        device_class=SensorDeviceClass.VOLTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
        device_type="vebus",
        value_fn=lambda d: d.vebus.ac_input_voltage if d.vebus else None,
    ),
    VictronSensorDescription(
        key="vebus_ac_input_current",
        translation_key="vebus_ac_input_current",
        native_unit_of_measurement=UnitOfElectricCurrent.AMPERE,
        device_class=SensorDeviceClass.CURRENT,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
        device_type="vebus",
        value_fn=lambda d: d.vebus.ac_input_current if d.vebus else None,
    ),
    VictronSensorDescription(
        key="vebus_ac_input_frequency",
        translation_key="vebus_ac_input_frequency",
        native_unit_of_measurement=UnitOfFrequency.HERTZ,
        device_class=SensorDeviceClass.FREQUENCY,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=2,
        device_type="vebus",
        value_fn=lambda d: d.vebus.ac_input_frequency if d.vebus else None,
    ),
    VictronSensorDescription(
        key="vebus_ac_input_power",
        translation_key="vebus_ac_input_power",
        native_unit_of_measurement=UnitOfPower.WATT,
        device_class=SensorDeviceClass.POWER,
        state_class=SensorStateClass.MEASUREMENT,
        device_type="vebus",
        value_fn=lambda d: d.vebus.ac_input_power if d.vebus else None,
    ),
    VictronSensorDescription(
        key="vebus_ac_output_voltage",
        translation_key="vebus_ac_output_voltage",
        native_unit_of_measurement=UnitOfElectricPotential.VOLT,
        device_class=SensorDeviceClass.VOLTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
        device_type="vebus",
        value_fn=lambda d: d.vebus.ac_output_voltage if d.vebus else None,
    ),
    VictronSensorDescription(
        key="vebus_ac_output_current",
        translation_key="vebus_ac_output_current",
        native_unit_of_measurement=UnitOfElectricCurrent.AMPERE,
        device_class=SensorDeviceClass.CURRENT,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
        device_type="vebus",
        value_fn=lambda d: d.vebus.ac_output_current if d.vebus else None,
    ),
    VictronSensorDescription(
        key="vebus_ac_output_frequency",
        translation_key="vebus_ac_output_frequency",
        native_unit_of_measurement=UnitOfFrequency.HERTZ,
        device_class=SensorDeviceClass.FREQUENCY,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=2,
        device_type="vebus",
        value_fn=lambda d: d.vebus.ac_output_frequency if d.vebus else None,
    ),
    VictronSensorDescription(
        key="vebus_ac_output_power",
        translation_key="vebus_ac_output_power",
        native_unit_of_measurement=UnitOfPower.WATT,
        device_class=SensorDeviceClass.POWER,
        state_class=SensorStateClass.MEASUREMENT,
        device_type="vebus",
        value_fn=lambda d: d.vebus.ac_output_power if d.vebus else None,
    ),
    VictronSensorDescription(
        key="vebus_state",
        translation_key="vebus_state",
        device_type="vebus",
        value_fn=lambda d: d.vebus.vebus_state if d.vebus else None,
    ),
    VictronSensorDescription(
        key="vebus_battery_voltage",
        translation_key="vebus_battery_voltage",
        native_unit_of_measurement=UnitOfElectricPotential.VOLT,
        device_class=SensorDeviceClass.VOLTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=2,
        device_type="vebus",
        value_fn=lambda d: d.vebus.battery_voltage if d.vebus else None,
    ),
    VictronSensorDescription(
        key="vebus_battery_current",
        translation_key="vebus_battery_current",
        native_unit_of_measurement=UnitOfElectricCurrent.AMPERE,
        device_class=SensorDeviceClass.CURRENT,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
        device_type="vebus",
        value_fn=lambda d: d.vebus.battery_current if d.vebus else None,
    ),
    VictronSensorDescription(
        key="vebus_battery_temperature",
        translation_key="vebus_battery_temperature",
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        device_class=SensorDeviceClass.TEMPERATURE,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
        device_type="vebus",
        value_fn=lambda d: d.vebus.battery_temperature if d.vebus else None,
    ),
    VictronSensorDescription(
        key="vebus_battery_soc",
        translation_key="vebus_battery_soc",
        native_unit_of_measurement=PERCENTAGE,
        device_class=SensorDeviceClass.BATTERY,
        state_class=SensorStateClass.MEASUREMENT,
        device_type="vebus",
        value_fn=lambda d: d.vebus.battery_soc if d.vebus else None,
    ),
    VictronSensorDescription(
        key="vebus_dc_power",
        translation_key="vebus_dc_power",
        native_unit_of_measurement=UnitOfPower.WATT,
        device_class=SensorDeviceClass.POWER,
        state_class=SensorStateClass.MEASUREMENT,
        device_type="vebus",
        value_fn=lambda d: d.vebus.dc_power if d.vebus else None,
    ),
)

ALL_SENSOR_DESCRIPTIONS = SYSTEM_SENSORS + SOLAR_CHARGER_SENSORS + VEBUS_SENSORS

# Map device_type to (device_id_suffix, device_name, device_model, is_child)
DEVICE_TYPE_INFO: dict[str, tuple[str, str, str, bool]] = {
    "system": ("system_100", "Victron System", "Cerbo GX", False),
    "solar_charger": ("solar_223", "MPPT Solar Charger", "SmartSolar MPPT", True),
    "vebus": ("vebus_227", "VE.Bus Inverter", "MultiPlus", True),
}


async def async_setup_entry(
    hass: HomeAssistant,
    entry: VictronModbusConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up Victron Modbus sensor entities."""
    runtime_data = entry.runtime_data
    coordinator = runtime_data.coordinator
    entry_id = entry.entry_id

    # Determine which device types were discovered
    discovered_types = {d.device_type for d in runtime_data.devices}

    # System device ID is the parent for via_device
    system_device_id = f"{entry_id}_system_100"

    entities: list[VictronModbusSensor] = []
    for description in ALL_SENSOR_DESCRIPTIONS:
        if description.device_type not in discovered_types:
            continue

        info = DEVICE_TYPE_INFO[description.device_type]
        device_id_suffix, device_name, device_model, is_child = info
        device_id = f"{entry_id}_{device_id_suffix}"

        entities.append(
            VictronModbusSensor(
                coordinator=coordinator,
                description=description,
                device_id=device_id,
                device_name=device_name,
                device_model=device_model,
                via_device_id=system_device_id if is_child else None,
            )
        )

    async_add_entities(entities)


class VictronModbusSensor(VictronModbusEntity, SensorEntity):
    """Sensor entity for Victron Modbus."""

    entity_description: VictronSensorDescription

    def __init__(
        self,
        coordinator: VictronModbusCoordinator,
        description: VictronSensorDescription,
        device_id: str,
        device_name: str,
        device_model: str,
        via_device_id: str | None = None,
    ) -> None:
        super().__init__(
            coordinator, description, device_id, device_name, device_model, via_device_id
        )
        self.entity_description = description

    @property
    def native_value(self) -> StateType:
        """Return the state of the sensor."""
        if self.coordinator.data is None:
            return None
        return self.entity_description.value_fn(self.coordinator.data)
