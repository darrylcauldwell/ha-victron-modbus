# ha-victron-modbus

Home Assistant custom integration for Victron Energy systems via Modbus TCP. Connects to a Cerbo GX gateway and creates sensor entities for all discovered devices.

## Prerequisites

- Victron Cerbo GX with Modbus TCP enabled (Settings > Services > Modbus TCP)
- Network access from Home Assistant to the Cerbo GX on port 502

## Installation

Copy `custom_components/victron_modbus/` to your Home Assistant `custom_components/` directory and restart.

## Configuration

1. Go to **Settings > Devices & Services > Add Integration**
2. Search for **Victron Modbus TCP**
3. Enter the IP address of your Cerbo GX (default port: 502)
4. The integration validates the connection and auto-discovers all connected devices

### Options

After setup, configure via the integration's options:

- **Update interval**: 10–300 seconds (default: 30s)

Changing the interval triggers an automatic reload.

## Architecture

```
Cerbo GX (Modbus TCP :502)
    │
    ▼
VictronClient (aiovictron)
    │  ┌─ Unit 100: System registers
    │  ├─ Unit 223: Solar Charger registers
    │  └─ Unit 227: VE.Bus registers
    ▼
VictronModbusCoordinator (DataUpdateCoordinator)
    │  Polls every update_interval seconds
    │  asyncio.Lock serialises reads (Modbus is single-threaded)
    │  Auto-reconnects on disconnect
    ▼
28 Sensor Entities
```

### Coordinator behaviour

- A single `DataUpdateCoordinator` polls all unit IDs sequentially through one TCP connection.
- An `asyncio.Lock` serialises Modbus reads — the protocol only handles one request at a time.
- If the connection drops, the coordinator reconnects automatically on the next update cycle.
- aiovictron exceptions are mapped to `UpdateFailed` with translation keys for the HA error log:

| Exception | Translation Key |
|-----------|----------------|
| `VictronConnectionError` | `connection_error` |
| `VictronTimeoutError` | `timeout_error` |
| `VictronNoDevicesError` | `no_devices` |
| `VictronModbusError` | `modbus_error` |
| `VictronError` | `update_error` |

## Device Hierarchy

Three devices appear in the Home Assistant device registry:

| Device | Unit ID | Model | Role |
|--------|---------|-------|------|
| **Victron System** | 100 | Cerbo GX | Parent device |
| MPPT Solar Charger | 223 | SmartSolar MPPT | Child of System |
| VE.Bus Inverter | 227 | MultiPlus | Child of System |

The Solar Charger and VE.Bus devices show as children of the System device via the `via_device` relationship.

## Sensor Reference

### System Sensors (8)

| Entity Key | Name | Device Class | Unit | State Class | Precision |
|-----------|------|--------------|------|-------------|-----------|
| `system_battery_voltage` | Battery voltage | Voltage | V | Measurement | 1 |
| `system_battery_current` | Battery current | Current | A | Measurement | 1 |
| `system_battery_power` | Battery power | Power | W | Measurement | — |
| `system_battery_soc` | Battery SOC | Battery | % | Measurement | — |
| `system_battery_state` | Battery state | — | — | — | — |
| `system_pv_power` | PV power | Power | W | Measurement | — |
| `system_grid_power_l1` | Grid power L1 | Power | W | Measurement | — |
| `system_ac_consumption_l1` | AC consumption L1 | Power | W | Measurement | — |

**Notes**: `battery_state` is a numeric code (0=idle, 1=charging, 2=discharging). `grid_power_l1` is negative when exporting. `battery_current` and `battery_power` are negative when discharging.

### Solar Charger Sensors (8)

| Entity Key | Name | Device Class | Unit | State Class | Precision |
|-----------|------|--------------|------|-------------|-----------|
| `solar_charger_state` | Charger state | — | — | — | — |
| `solar_pv_voltage` | PV voltage | Voltage | V | Measurement | 1 |
| `solar_pv_current` | PV current | Current | A | Measurement | 1 |
| `solar_pv_power` | PV power | Power | W | Measurement | — |
| `solar_yield_today` | Yield today | Energy | kWh | Total | 1 |
| `solar_max_charge_power_today` | Max charge power today | Power | W | Measurement | — |
| `solar_battery_voltage` | Battery voltage | Voltage | V | Measurement | 2 |
| `solar_battery_current` | Battery current | Current | A | Measurement | 1 |

**Notes**: `charger_state` is a numeric code (0=off, 1=low power, 2=fault, 3=bulk, 4=absorption, 5=float). `solar_battery_voltage` has precision 2 (from scale÷100) for finer granularity than the system-level battery voltage.

### VE.Bus Inverter Sensors (12)

| Entity Key | Name | Device Class | Unit | State Class | Precision |
|-----------|------|--------------|------|-------------|-----------|
| `vebus_ac_input_voltage` | AC input voltage | Voltage | V | Measurement | 1 |
| `vebus_ac_input_current` | AC input current | Current | A | Measurement | 1 |
| `vebus_ac_input_frequency` | AC input frequency | Frequency | Hz | Measurement | 2 |
| `vebus_ac_input_power` | AC input power | Power | W | Measurement | — |
| `vebus_ac_output_voltage` | AC output voltage | Voltage | V | Measurement | 1 |
| `vebus_ac_output_current` | AC output current | Current | A | Measurement | 1 |
| `vebus_ac_output_frequency` | AC output frequency | Frequency | Hz | Measurement | 2 |
| `vebus_ac_output_power` | AC output power | Power | W | Measurement | — |
| `vebus_state` | VE.Bus state | — | — | — | — |
| `vebus_battery_voltage` | Battery voltage | Voltage | V | Measurement | 2 |
| `vebus_battery_current` | Battery current | Current | A | Measurement | 1 |
| `vebus_battery_soc` | Battery SOC | Battery | % | Measurement | — |

**Notes**: `vebus_state` is a numeric code (0=off, 1=charger only, 2=inverter only, 3=search, 4=passthru, 5=charging+inverting). AC input values are negative when exporting to grid. `battery_current` is positive when charging.

## Diagnostics

The integration provides a diagnostics download (Settings > Devices & Services > Victron > ... > Download diagnostics) containing:

- **config_entry**: Host and port configuration
- **discovered_devices**: List of discovered unit IDs, device types, and product names
- **sensor_data**: Current values for all system, solar charger, and VE.Bus fields

## Development

```bash
git clone https://github.com/darrylcauldwell/ha-victron-modbus.git
cd ha-victron-modbus
pip install -e ".[dev]"
pip install pytest-homeassistant-custom-component
pytest
```

## License

MIT
