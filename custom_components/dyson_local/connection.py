"""Manage discovered connections and refresh recovered devices."""

import asyncio
import logging

_LOGGER = logging.getLogger(__name__)
RETRY_INTERVAL = 30


class DiscoveredConnection:
    """Retry a discovered address until setup succeeds or the entry unloads."""

    def __init__(self, loop, connect, is_connected=None, name="device"):
        self._loop = loop
        self._connect = connect
        self._is_connected = is_connected or (lambda: False)
        self._name = name
        self._host = None
        self._pending_host = None
        self._waiting = False
        self._stopping = False
        self._wake = asyncio.Event()
        self._task = None
        self._switch_task = None

    def discovered(self, host):
        """Receive an address from the discovery thread."""
        self._loop.call_soon_threadsafe(self._start, host)

    def _start(self, host):
        if self._stopping:
            return
        changed = self._host != host
        if changed and self._host is not None and (
            self._attempting() or self._is_connected()
        ):
            # Anything on the LAN can announce a Dyson's serial over mDNS, and
            # connecting sends that address the device's MQTT credential. So
            # never move a working (or in-progress) connection to an announced
            # address. Hold it, and use it only once the current address has
            # stopped answering (see connection_lost and _run).
            if host != self._pending_host:
                _LOGGER.warning(
                    "Dyson %s announced a new address %s while using %s. "
                    "Keeping the current address; the new one is only tried "
                    "if %s stops answering",
                    self._name, host, self._host, self._host,
                )
            self._pending_host = host
            return
        if not changed:
            self._pending_host = None
        elif self._host is not None:
            _LOGGER.warning(
                "Dyson %s address changed from %s to %s",
                self._name, self._host, host,
            )
        self._host = host
        if self._task is None or (self._task.done() and changed):
            self._task = self._loop.create_task(self._run())
            self._task.add_done_callback(self._finished)
        elif changed and not self._task.done():
            self._wake.set()

    def _finished(self, task):
        if not task.cancelled() and (error := task.exception()) is not None:
            _LOGGER.error(
                "Unexpected error setting up discovered Dyson device",
                exc_info=(type(error), error, error.__traceback__),
            )

    async def _run(self):
        while not self._stopping:
            host = self._host
            self._wake.clear()
            if await self._connect(host):
                if self._host == host or self._stopping:
                    return
                continue
            if self._stopping:
                return
            if self._pending_host is not None:
                # The address we were trying didn't answer: fall back to the
                # address discovery reported in the meantime.
                self._adopt_pending()
                continue
            self._waiting = True
            try:
                await asyncio.wait_for(self._wake.wait(), timeout=RETRY_INTERVAL)
            except asyncio.TimeoutError:
                pass
            finally:
                self._waiting = False

    def _attempting(self):
        """Whether a connection attempt is queued or in flight."""
        return self._task is not None and not self._task.done() and not self._waiting

    def _adopt_pending(self):
        host, self._pending_host = self._pending_host, None
        _LOGGER.warning(
            "Dyson %s did not answer at %s; switching to discovered address %s",
            self._name, self._host, host,
        )
        self._host = host

    def connection_lost(self):
        """Note that an established connection dropped (event loop only).

        paho-mqtt keeps reconnecting to the current address on its own. If
        discovery has reported another address, switch to it only if the
        device is still unreachable after RETRY_INTERVAL.
        """
        if self._stopping or self._pending_host is None:
            return
        if self._switch_task is None or self._switch_task.done():
            self._switch_task = self._loop.create_task(self._switch_if_still_lost())

    async def _switch_if_still_lost(self):
        await asyncio.sleep(RETRY_INTERVAL)
        if self._stopping or self._is_connected() or self._pending_host is None:
            return
        self._adopt_pending()
        if self._task is None or self._task.done():
            self._task = self._loop.create_task(self._run())
            self._task.add_done_callback(self._finished)
        else:
            self._wake.set()

    async def close(self):
        """Stop retries and wait for an in-flight connection attempt."""
        self._stopping = True
        self._wake.set()
        if self._switch_task is not None:
            self._switch_task.cancel()
        if self._task is not None:
            await self._task

    @property
    def stopping(self):
        """Whether the entry is being unloaded."""
        return self._stopping

    @property
    def has_address(self):
        """Whether discovery has already supplied an address."""
        return self._host is not None


class ReconnectRefresh:
    """Refresh state after an established connection recovers."""

    def __init__(self, loop, device, refresh, on_disconnect=None):
        self._loop = loop
        self._device = device
        self._refresh = refresh
        self._on_disconnect = on_disconnect
        self._connected = device.is_connected
        self._closed = False
        self._pending = False
        self._task = None
        device.add_message_listener(self._on_message)
        self._on_message(None)

    def _on_message(self, _message):
        self._loop.call_soon_threadsafe(self._state_changed, self._device.is_connected)

    def _state_changed(self, connected):
        if self._closed:
            return
        reconnected = connected and not self._connected
        lost = self._connected and not connected
        self._connected = connected
        if lost and self._on_disconnect is not None:
            self._on_disconnect()
        if not reconnected:
            return
        self._pending = True
        if self._task is None or self._task.done():
            self._task = self._loop.create_task(self._run())
            self._task.add_done_callback(self._finished)

    async def _run(self):
        while self._pending and not self._closed:
            self._pending = False
            if self._device.is_connected:
                await self._refresh()

    def _finished(self, task):
        if not task.cancelled() and (error := task.exception()) is not None:
            _LOGGER.error(
                "Unexpected error refreshing reconnected Dyson device",
                exc_info=(type(error), error, error.__traceback__),
            )

    async def close(self):
        """Remove the listener and wait for any active refresh."""
        self._closed = True
        self._device.remove_message_listener(self._on_message)
        if self._task is not None:
            await self._task
