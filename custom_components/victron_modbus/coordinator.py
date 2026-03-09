"""Data update coordinator for Victron Modbus."""

from __future__ import annotations

import asyncio
from dataclasses import dataclass
from datetime import timedelta
import logging

from aiovictron import (
    DeviceIdentity,
    VictronClient,
    VictronConnectionError,
    VictronData,
    VictronError,
    VictronModbusError,
    VictronNoDevicesError,
    VictronTimeoutError,
)

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import CONF_UPDATE_INTERVAL, DEFAULT_UPDATE_INTERVAL, DOMAIN

_LOGGER = logging.getLogger(__name__)

type VictronModbusConfigEntry = ConfigEntry["VictronModbusRuntimeData"]


@dataclass
class VictronModbusRuntimeData:
    """Runtime data for the Victron Modbus config entry."""

    coordinator: VictronModbusCoordinator
    devices: tuple[DeviceIdentity, ...]


class VictronModbusCoordinator(DataUpdateCoordinator[VictronData]):
    """Coordinator for fetching Victron Modbus data."""

    config_entry: VictronModbusConfigEntry
    devices: tuple[DeviceIdentity, ...] = ()

    def __init__(
        self,
        hass: HomeAssistant,
        config_entry: VictronModbusConfigEntry,
        client: VictronClient,
    ) -> None:
        interval = config_entry.options.get(
            CONF_UPDATE_INTERVAL, DEFAULT_UPDATE_INTERVAL
        )
        super().__init__(
            hass,
            _LOGGER,
            config_entry=config_entry,
            name=DOMAIN,
            update_interval=timedelta(seconds=interval),
        )
        self.client = client
        self._update_lock = asyncio.Lock()

    async def _async_update_data(self) -> VictronData:
        """Fetch data from the Victron system."""
        async with self._update_lock:
            return await self._do_update()

    async def _do_update(self) -> VictronData:
        """Perform the actual data fetch (must be called under lock)."""
        try:
            if not self.client.connected:
                await self.client.connect()
            data = await self.client.get_data()
            self.devices = data.discovered_devices
            return data
        except VictronConnectionError as err:
            raise UpdateFailed(
                translation_domain=DOMAIN,
                translation_key="connection_error",
            ) from err
        except VictronTimeoutError as err:
            raise UpdateFailed(
                translation_domain=DOMAIN,
                translation_key="timeout_error",
            ) from err
        except VictronNoDevicesError as err:
            raise UpdateFailed(
                translation_domain=DOMAIN,
                translation_key="no_devices",
            ) from err
        except VictronModbusError as err:
            raise UpdateFailed(
                translation_domain=DOMAIN,
                translation_key="modbus_error",
                translation_placeholders={"error": str(err)},
            ) from err
        except VictronError as err:
            raise UpdateFailed(
                translation_domain=DOMAIN,
                translation_key="update_error",
                translation_placeholders={"error": str(err)},
            ) from err
