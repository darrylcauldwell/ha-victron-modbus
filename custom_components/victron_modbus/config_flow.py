"""Config flow for Victron Modbus."""

from __future__ import annotations

import logging
from typing import Any

from aiovictron import (
    VictronClient,
    VictronConnectionError,
    VictronNoDevicesError,
    VictronTimeoutError,
)
import voluptuous as vol

from homeassistant.config_entries import (
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlow,
)
from homeassistant.core import callback

from .const import (
    CONF_HOST,
    CONF_PORT,
    CONF_UPDATE_INTERVAL,
    DEFAULT_PORT,
    DEFAULT_UPDATE_INTERVAL,
    DOMAIN,
)

_LOGGER = logging.getLogger(__name__)

STEP_USER_DATA_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_HOST, default="192.168.1.153"): str,
        vol.Optional(CONF_PORT, default=DEFAULT_PORT): int,
    }
)


class VictronModbusConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Victron Modbus."""

    VERSION = 1

    @staticmethod
    @callback
    def async_get_options_flow(
        config_entry,
    ) -> VictronModbusOptionsFlow:
        return VictronModbusOptionsFlow()

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        errors: dict[str, str] = {}

        if user_input is not None:
            host = user_input[CONF_HOST].strip()
            port = user_input.get(CONF_PORT, DEFAULT_PORT)

            client = VictronClient(host, port=port)

            try:
                devices = await client.validate_connection()
            except VictronConnectionError:
                errors["base"] = "cannot_connect"
            except VictronTimeoutError:
                errors["base"] = "timeout"
            except VictronNoDevicesError:
                errors["base"] = "no_devices"
            except Exception:
                _LOGGER.exception("Unexpected exception during validation")
                errors["base"] = "unknown"
            else:
                unique_id = f"{host}:{port}"
                await self.async_set_unique_id(unique_id)
                self._abort_if_unique_id_configured()

                device_names = ", ".join(d.product_name for d in devices)

                return self.async_create_entry(
                    title=f"Victron ({host})",
                    data={
                        CONF_HOST: host,
                        CONF_PORT: port,
                    },
                )
            finally:
                await client.close()

        return self.async_show_form(
            step_id="user",
            data_schema=STEP_USER_DATA_SCHEMA,
            errors=errors,
        )


class VictronModbusOptionsFlow(OptionsFlow):
    """Handle options flow for Victron Modbus."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        if user_input is not None:
            return self.async_create_entry(
                data={
                    CONF_UPDATE_INTERVAL: user_input[CONF_UPDATE_INTERVAL],
                }
            )

        schema = vol.Schema(
            {
                vol.Required(
                    CONF_UPDATE_INTERVAL,
                    default=self.config_entry.options.get(
                        CONF_UPDATE_INTERVAL, DEFAULT_UPDATE_INTERVAL
                    ),
                ): vol.All(int, vol.Range(min=10, max=300)),
            }
        )

        return self.async_show_form(step_id="init", data_schema=schema)
