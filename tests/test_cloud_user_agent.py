"""The MyDyson API must not be called with the rate-limited User-Agent."""

from libdyson.cloud import account

import custom_components.dyson_local  # noqa: F401  (applies the override)


def test_cloud_user_agent_overridden():
    assert account.DYSON_API_HEADERS["User-Agent"] == "okhttp/4.12.0"
