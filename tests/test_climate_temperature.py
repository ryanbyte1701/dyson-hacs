"""Tests for heater target temperature conversion and Cool-mode slider."""

from unittest.mock import MagicMock

from libdyson import DysonPureHotCool
import pytest

from custom_components.dyson_local.climate import DysonPureHotCoolEntity


def _device_with_status(hmax: str, hmod: str) -> DysonPureHotCool:
    device = DysonPureHotCool("SERIAL", "credential", "527")
    device._status = {"hmax": hmax, "hmod": hmod}
    device._set_configuration = MagicMock()
    return device


@pytest.mark.parametrize(
    ("hmax", "expected"),
    [("2932", 20.0), ("2937", 20.5), ("2930", 20.0), ("2742", 1.0), ("3100", 37.0)],
)
def test_target_reads_whole_and_half_degrees(hmax, expected):
    """Upstream #39: 2932 showed as 20.2 because 273 was subtracted."""
    entity = DysonPureHotCoolEntity(_device_with_status(hmax, "HEAT"), "Heater")
    assert entity.native_target_temperature == expected
    assert entity.target_temperature_step == 0.5


@pytest.mark.parametrize(("celsius", "hmax"), [(20, "2932"), (20.5, "2937"), (37, "3100"), (1, "2742")])
def test_set_temperature_in_heat_mode(celsius, hmax):
    device = _device_with_status("2932", "HEAT")
    DysonPureHotCoolEntity(device, "Heater").set_temperature(temperature=celsius)
    device._set_configuration.assert_called_once_with(hmod="HEAT", hmax=hmax)


def test_set_temperature_in_cool_mode_keeps_cool():
    """Upstream #133: moving the slider in Cool mode must not switch to Heat."""
    device = _device_with_status("2932", "OFF")
    DysonPureHotCoolEntity(device, "Heater").set_temperature(temperature=22)
    device._set_configuration.assert_called_once_with(hmax="2952")


def test_filter_life_sensors_keep_statistics():
    """Upstream #316: filter life sensors need a state_class for long-term stats."""
    from homeassistant.components.sensor import SensorStateClass

    from custom_components.dyson_local import sensor

    for cls in (
        sensor.DysonFilterLifeSensor,
        sensor.DysonFilterLifeSensorPercentage,
        sensor.DysonCarbonFilterLifeSensor,
        sensor.DysonHEPAFilterLifeSensor,
        sensor.DysonCombinedFilterLifeSensor,
        sensor.DysonNextDeepCleanSensor,
    ):
        assert cls(MagicMock(), "Fan").state_class == SensorStateClass.MEASUREMENT, cls.__name__
