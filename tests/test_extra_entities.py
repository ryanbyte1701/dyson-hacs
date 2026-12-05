"""Tests for the sleep timer number and the auto mode / oscillation switches."""

from types import SimpleNamespace
from unittest.mock import MagicMock

from libdyson.const import ENVIRONMENTAL_OFF
import pytest

from custom_components.dyson_local.number import DysonSleepTimerNumber
from custom_components.dyson_local.switch import (
    DysonAutoModeSwitchEntity,
    DysonOscillationSwitchEntity,
)


@pytest.mark.parametrize(
    ("raw", "expected"), [(ENVIRONMENTAL_OFF, 0), (120, 120), (None, None), (-2, None)]
)
def test_sleep_timer_value(raw, expected):
    entity = SimpleNamespace(_device=MagicMock(sleep_timer=raw))
    assert DysonSleepTimerNumber.native_value.fget(entity) == expected


def test_auto_mode_switch():
    device = MagicMock(auto_mode=True)
    entity = DysonAutoModeSwitchEntity(device, "Fan")
    assert entity.is_on is True
    entity.turn_off()
    device.disable_auto_mode.assert_called_once_with()


def test_oscillation_switch_uses_fallback_sweep():
    device = MagicMock(
        oscillation=False, oscillation_angle_low=180, oscillation_angle_high=180
    )
    entity = DysonOscillationSwitchEntity(device, "Fan")
    entity.turn_on()
    device.enable_oscillation.assert_called_once_with(135, 225)
    entity.turn_off()
    device.disable_oscillation.assert_called_once_with()


def test_cool_cf1_is_created_locally():
    from libdyson import DysonPureCool

    from custom_components.dyson_local import get_device
    from custom_components.dyson_local.fan import DysonCoolCF1Entity, FanEntityFeature

    device = get_device("SERIAL", "credential", "739")
    assert isinstance(device, DysonPureCool)
    assert device.device_type == "739"
    entity = DysonCoolCF1Entity(device, "Desk fan")
    assert not entity.supported_features & FanEntityFeature.DIRECTION
    assert entity.supported_features & FanEntityFeature.OSCILLATE
