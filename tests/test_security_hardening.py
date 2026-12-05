"""Tests for the input validation and connection hardening."""

import asyncio
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest
import voluptuous as vol

from custom_components.dyson_local import config_flow, get_device
from custom_components.dyson_local.config_flow import (
    DysonLocalConfigFlow,
    InvalidHost,
    is_valid_host,
    is_valid_serial,
)
from custom_components.dyson_local.fan import SET_ANGLE_SCHEMA


@pytest.mark.parametrize(
    "serial", ["NK6-EU-MNA1234A", "JJ5-EU-AAA0000A", "nk6-eu-mna1234a"]
)
def test_valid_serials(serial):
    assert is_valid_serial(serial)


@pytest.mark.parametrize(
    "serial",
    ["", "#", "+", "NK6-EU-MNA1234A/#", "438/+/status", "A B", "A\n", "x" * 65],
)
def test_serials_that_could_alter_the_mqtt_topic_are_rejected(serial):
    assert not is_valid_serial(serial)


@pytest.mark.parametrize(
    "host", ["192.168.1.50", "fe80::1", "dyson-fan", "dyson-fan.lan", "fan.local."]
)
def test_valid_hosts(host):
    assert is_valid_host(host)


@pytest.mark.parametrize(
    "host",
    ["", "http://192.168.1.50", "192.168.1.50:1883", "a b", "fan/#", "-fan", "a..b", "fan\n"],
)
def test_invalid_hosts(host):
    assert not is_valid_host(host)


class _FakeHass:
    """Runs executor jobs inline and records them."""

    def __init__(self):
        self.jobs = []

    async def async_add_executor_job(self, func, *args):
        self.jobs.append(func)
        return func(*args)


def _flow(monkeypatch, device):
    flow = DysonLocalConfigFlow()
    flow.hass = _FakeHass()
    monkeypatch.setattr(config_flow, "get_device", lambda *args: device)
    return flow


def test_try_connect_rejects_invalid_host_before_connecting(monkeypatch):
    device = MagicMock()
    flow = _flow(monkeypatch, device)
    with pytest.raises(InvalidHost):
        asyncio.run(
            flow._async_try_connect("NK6-EU-MNA1234A", "CRED", "438", "bad host/#")
        )
    device.connect.assert_not_called()


def test_try_connect_runs_off_the_loop_and_closes_the_test_connection(monkeypatch):
    device = MagicMock()
    flow = _flow(monkeypatch, device)
    asyncio.run(
        flow._async_try_connect("NK6-EU-MNA1234A", "CRED", "438", " 192.168.1.50 ")
    )
    device.connect.assert_called_once_with("192.168.1.50")
    device.disconnect.assert_called_once_with()
    assert flow.hass.jobs == [device.connect, device.disconnect]


def test_secret_fields_are_masked_and_not_prefilled():
    flow = DysonLocalConfigFlow()
    flow.hass = _FakeHass()
    flow.async_show_form = lambda **kwargs: kwargs

    for step, secret in (
        (flow.async_step_wifi, "password"),
        (flow.async_step_manual, "credential"),
        (flow.async_step_email_otp, "password"),
    ):
        schema = asyncio.run(step())["data_schema"].schema
        marker = next(key for key in schema if key == secret)
        assert schema[marker] is config_flow.PASSWORD_SELECTOR
        assert marker.default is vol.UNDEFINED


def test_manual_step_rejects_wildcard_serial(monkeypatch):
    device = MagicMock()
    flow = _flow(monkeypatch, device)
    flow.async_show_form = lambda **kwargs: kwargs
    result = asyncio.run(
        flow.async_step_manual(
            {"serial": "NK6-EU-MNA1234A/#", "credential": "CRED", "device_type": "438"}
        )
    )
    assert result["errors"] == {"base": "invalid_serial"}
    device.connect.assert_not_called()


@pytest.mark.parametrize(
    "payload",
    [b"\xff\xfe", b"not json", b"[]", b"{}", b'{"msg": "CURRENT-STATE"}'],
)
def test_malformed_mqtt_message_does_not_raise(payload):
    device = get_device("NK6-EU-MNA1234A", "CRED", "438")
    device._on_message(None, None, SimpleNamespace(payload=payload))


def test_well_formed_mqtt_message_still_updates_state():
    device = get_device("NK6-EU-MNA1234A", "CRED", "438")
    device._on_message(
        None,
        None,
        SimpleNamespace(
            payload=b'{"msg": "CURRENT-STATE", "product-state": {"fpwr": "ON"}}'
        ),
    )
    assert device.is_on is True


@pytest.mark.parametrize("angle", [0, 4, 356, 100000])
def test_set_angle_rejects_out_of_range(angle):
    with pytest.raises(vol.Invalid):
        vol.Schema(SET_ANGLE_SCHEMA)({"angle_low": angle, "angle_high": 180})


def test_set_angle_accepts_valid_range():
    assert vol.Schema(SET_ANGLE_SCHEMA)({"angle_low": 5, "angle_high": 355})
