"""Tests for KNX entity helpers."""

from types import SimpleNamespace
from typing import cast

import pytest
from xknx.telegram.address import GroupAddress, GroupAddressType

from homeassistant.components.knx.const import DOMAIN
from homeassistant.components.knx.entity import get_yaml_unique_id
from homeassistant.components.knx.knx_module import KNXModule
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er


def _knx_module(hass: HomeAssistant) -> KNXModule:
    """Return the part of KNXModule needed by the unique ID helper."""
    return cast(KNXModule, SimpleNamespace(hass=hass))


def test_yaml_unique_id_ignores_global_address_format(
    hass: HomeAssistant, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Test new YAML IDs use a stable group address format."""
    group_address = GroupAddress("1/28")
    monkeypatch.setattr(GroupAddress, "address_format", GroupAddressType.SHORT)

    assert (
        get_yaml_unique_id(_knx_module(hass), Platform.SWITCH, group_address)
        == "1/0/28"
    )


def test_yaml_unique_id_preserves_existing_short_format(
    hass: HomeAssistant, entity_registry: er.EntityRegistry
) -> None:
    """Test an existing two-level ID remains in use."""
    entity_registry.async_get_or_create(
        Platform.SWITCH,
        DOMAIN,
        "1/28",
        suggested_object_id="test",
    )

    assert (
        get_yaml_unique_id(_knx_module(hass), Platform.SWITCH, GroupAddress("1/28"))
        == "1/28"
    )


def test_yaml_unique_id_prefers_original_long_format(
    hass: HomeAssistant, entity_registry: er.EntityRegistry
) -> None:
    """Test the pre-import ID wins if duplicate formats exist."""
    for unique_id in ("1/0/28", "1/28"):
        entity_registry.async_get_or_create(
            Platform.SWITCH,
            DOMAIN,
            unique_id,
            suggested_object_id=unique_id.replace("/", "_"),
        )

    assert (
        get_yaml_unique_id(_knx_module(hass), Platform.SWITCH, GroupAddress("1/28"))
        == "1/0/28"
    )


def test_yaml_unique_id_formats_composite_ids(hass: HomeAssistant) -> None:
    """Test all group-address parts use the same stable format."""
    assert (
        get_yaml_unique_id(
            _knx_module(hass),
            Platform.COVER,
            GroupAddress("3/0"),
            GroupAddress("3/1"),
        )
        == "3/0/0_3/0/1"
    )
