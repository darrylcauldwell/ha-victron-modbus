"""Base entity for Victron Modbus."""

from __future__ import annotations

from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity import EntityDescription
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import VictronModbusCoordinator


class VictronModbusEntity(CoordinatorEntity[VictronModbusCoordinator]):
    """Base entity for Victron Modbus."""

    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: VictronModbusCoordinator,
        description: EntityDescription,
        device_id: str,
        device_name: str,
        device_model: str,
        via_device_id: str | None = None,
    ) -> None:
        super().__init__(coordinator)
        self.entity_description = description
        self._attr_unique_id = (
            f"{coordinator.config_entry.entry_id}_{device_id}_{description.key}"
        )

        device_info = DeviceInfo(
            identifiers={(DOMAIN, device_id)},
            name=device_name,
            manufacturer="Victron Energy",
            model=device_model,
        )
        if via_device_id is not None:
            device_info["via_device"] = (DOMAIN, via_device_id)

        self._attr_device_info = device_info
