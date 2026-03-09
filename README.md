# ha-victron-modbus

Home Assistant custom integration for Victron Energy systems via Modbus TCP (Cerbo GX).

## Installation

Copy `custom_components/victron_modbus/` to your Home Assistant `custom_components/` directory.

### Prerequisites

- Victron Cerbo GX with Modbus TCP enabled (Settings > Services > Modbus TCP)
- Network access from HA to the Cerbo GX on port 502

## Configuration

1. Go to Settings > Devices & Services > Add Integration
2. Search for "Victron Modbus TCP"
3. Enter the IP address of your Cerbo GX (default port: 502)
4. The integration auto-discovers all connected devices

## Supported Devices

| Unit ID | Device | Sensors |
|---------|--------|---------|
| 100 | System (Cerbo GX) | 8 |
| 223 | MPPT Solar Charger | 8 |
| 227 | VE.Bus Inverter | 14 |

## Device Hierarchy

Each unit ID creates a separate HA device. Solar Charger and VE.Bus devices show as children of the System device in the device registry.

## Options

- **Update interval**: 10-300 seconds (default: 30s)

## License

MIT
