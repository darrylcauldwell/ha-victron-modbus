"""Tests for Victron Modbus config flow."""

from __future__ import annotations

from unittest.mock import AsyncMock, patch

import pytest

from aiovictron import (
    VictronConnectionError,
    VictronNoDevicesError,
    VictronTimeoutError,
)

from homeassistant import config_entries
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType

from custom_components.victron_modbus.const import (
    CONF_HOST,
    CONF_PORT,
    CONF_UPDATE_INTERVAL,
    DEFAULT_PORT,
    DEFAULT_UPDATE_INTERVAL,
    DOMAIN,
)

from .conftest import MOCK_DEVICES, MOCK_HOST


async def test_user_flow_success(
    hass: HomeAssistant, mock_victron_client: AsyncMock
) -> None:
    """Test successful user config flow."""
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    assert result["type"] is FlowResultType.FORM
    assert result["step_id"] == "user"

    result = await hass.config_entries.flow.async_configure(
        result["flow_id"],
        {CONF_HOST: MOCK_HOST, CONF_PORT: DEFAULT_PORT},
    )

    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["title"] == f"Victron ({MOCK_HOST})"
    assert result["data"] == {CONF_HOST: MOCK_HOST, CONF_PORT: DEFAULT_PORT}
    assert result["result"].unique_id == f"{MOCK_HOST}:{DEFAULT_PORT}"


async def test_user_flow_cannot_connect(
    hass: HomeAssistant, mock_victron_client: AsyncMock
) -> None:
    """Test config flow when connection fails."""
    mock_victron_client.validate_connection.side_effect = VictronConnectionError(
        "Cannot connect"
    )

    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"],
        {CONF_HOST: MOCK_HOST, CONF_PORT: DEFAULT_PORT},
    )

    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {"base": "cannot_connect"}


async def test_user_flow_timeout(
    hass: HomeAssistant, mock_victron_client: AsyncMock
) -> None:
    """Test config flow when connection times out."""
    mock_victron_client.validate_connection.side_effect = VictronTimeoutError(
        "Timeout"
    )

    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"],
        {CONF_HOST: MOCK_HOST, CONF_PORT: DEFAULT_PORT},
    )

    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {"base": "timeout"}


async def test_user_flow_no_devices(
    hass: HomeAssistant, mock_victron_client: AsyncMock
) -> None:
    """Test config flow when no devices are found."""
    mock_victron_client.validate_connection.side_effect = VictronNoDevicesError(
        "No devices"
    )

    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"],
        {CONF_HOST: MOCK_HOST, CONF_PORT: DEFAULT_PORT},
    )

    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {"base": "no_devices"}


async def test_user_flow_unknown_error(
    hass: HomeAssistant, mock_victron_client: AsyncMock
) -> None:
    """Test config flow when an unexpected error occurs."""
    mock_victron_client.validate_connection.side_effect = RuntimeError("Unexpected")

    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"],
        {CONF_HOST: MOCK_HOST, CONF_PORT: DEFAULT_PORT},
    )

    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {"base": "unknown"}


async def test_user_flow_already_configured(
    hass: HomeAssistant, mock_victron_client: AsyncMock
) -> None:
    """Test config flow aborts when already configured."""
    # First entry
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    await hass.config_entries.flow.async_configure(
        result["flow_id"],
        {CONF_HOST: MOCK_HOST, CONF_PORT: DEFAULT_PORT},
    )

    # Second entry with same host:port
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"],
        {CONF_HOST: MOCK_HOST, CONF_PORT: DEFAULT_PORT},
    )

    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "already_configured"


async def test_options_flow(
    hass: HomeAssistant,
    mock_victron_client: AsyncMock,
    mock_config_entry,
) -> None:
    """Test options flow for update interval."""
    await hass.config_entries.async_setup(mock_config_entry.entry_id)
    await hass.async_block_till_done()

    result = await hass.config_entries.options.async_init(
        mock_config_entry.entry_id
    )
    assert result["type"] is FlowResultType.FORM
    assert result["step_id"] == "init"

    result = await hass.config_entries.options.async_configure(
        result["flow_id"],
        {CONF_UPDATE_INTERVAL: 60},
    )

    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["data"] == {CONF_UPDATE_INTERVAL: 60}
