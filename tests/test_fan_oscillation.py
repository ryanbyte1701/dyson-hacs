"""Tests for turning on oscillation from the fan entity."""

from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from custom_components.dyson_local.fan import DysonFanEntity


def _call_oscillate(device):
    entity = SimpleNamespace(_device=device, name="test")
    DysonFanEntity.oscillate(entity, True)


@pytest.mark.parametrize(
    ("low", "high", "expected"),
    [
        (45, 315, (45, 315)),  # valid range is kept
        (180, 180, (135, 225)),  # fixed position: use default sweep
        (100, 110, (135, 225)),  # too narrow for the library
        (0, 400, (135, 225)),  # out of bounds
    ],
)
def test_oscillate_angle_capable(low, high, expected):
    device = MagicMock(oscillation_angle_low=low, oscillation_angle_high=high)
    _call_oscillate(device)
    device.enable_oscillation.assert_called_once_with(*expected)


def test_oscillate_without_angles():
    device = MagicMock(spec=["enable_oscillation", "disable_oscillation"])
    _call_oscillate(device)
    device.enable_oscillation.assert_called_once_with()


@pytest.mark.parametrize(
    ("is_on", "auto", "icon"),
    [(False, True, "mdi:fan-off"), (True, True, "mdi:fan-auto"), (True, False, "mdi:fan")],
)
def test_fan_icon_follows_preset(is_on, auto, icon):
    from custom_components.dyson_local.fan import DysonPureCoolEntity

    entity = DysonPureCoolEntity(MagicMock(is_on=is_on, auto_mode=auto), "Fan")
    assert entity.icon == icon
    assert entity.preset_mode in ("Auto", "Normal")


def test_hushjet_keeps_its_icon():
    from custom_components.dyson_local.fan import DysonHushJetEntity

    entity = DysonHushJetEntity(MagicMock(is_on=True, auto_mode=True), "Fan")
    assert entity.icon == "mdi:air-purifier"
