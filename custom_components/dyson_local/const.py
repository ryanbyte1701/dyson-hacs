"""Constants for Dyson Local."""

DOMAIN = "dyson_local"

CONF_SERIAL = "serial"
CONF_CREDENTIAL = "credential"
CONF_DEVICE_TYPE = "device_type"
# Address of the last successful connection for a discovery-based entry.
CONF_LAST_HOST = "last_host"

DATA_DEVICES = "devices"
DATA_DISCOVERY = "discovery"
DATA_COORDINATORS = "coordinators"

# Device types not yet supported by libdyson-neon.
# These are handled locally until upstream adds support.
DEVICE_TYPE_HUSHJET = "897"
DEVICE_TYPE_COOL_CF1 = "739"  # Cool CF1 desk fan: no sensors, no filter
DATA_CONNECTIONS = "connections"
DATA_RECONNECT_REFRESH = "reconnect_refresh"
