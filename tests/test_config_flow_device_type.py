"""Tests for resolving the MQTT device type during config flow."""

from types import SimpleNamespace

import pytest

from custom_components.dyson_local.config_flow import DysonLocalConfigFlow


def _info(product_type, variant=None, version="", device_type="LIB"):
    """Build a stand-in for DysonDeviceInfo."""
    return SimpleNamespace(
        product_type=product_type,
        variant=variant,
        version=version,
        get_device_type=lambda: device_type,
    )


@pytest.mark.parametrize(
    ("product_type", "variant", "expected"),
    [
        # Variant reported directly in the product type (issue #288)
        ("438K", None, "438K"),
        ("438M", None, "438M"),
        ("527K", None, "527K"),
        ("527M", None, "527M"),
        ("358E", None, "358E"),
        # Base product type with a separate variant field
        ("438", "k", "438K"),
        ("527", "M", "527M"),
        ("358", "E", "358E"),
        # Non-variant devices keep their mapping
        ("475", None, "475"),
        ("664", None, "664"),
        ("N223", None, "N223"),
        # HushJet Purifier Compact (not in libdyson-neon yet)
        ("897", None, "897"),
        ("HJ10", None, "897"),
        # Cool CF1 desk fan (not in libdyson-neon yet)
        ("739", None, "739"),
    ],
)
def test_resolve_device_type(product_type, variant, expected):
    """Variant-specific device types are preserved for the MQTT topic."""
    resolve = DysonLocalConfigFlow._resolve_device_type
    assert resolve(_info(product_type, variant)) == expected


def test_resolve_falls_back_to_library_without_variant():
    """Base types without a variant use the library (firmware detection)."""
    resolve = DysonLocalConfigFlow._resolve_device_type
    assert resolve(_info("438", None, device_type="438M")) == "438M"
    assert resolve(_info("438", " ", device_type="438")) == "438"


def test_resolve_unknown_product_type_uses_library():
    """Unknown product types defer to the library."""
    resolve = DysonLocalConfigFlow._resolve_device_type
    assert resolve(_info("999", None, device_type=None)) is None
