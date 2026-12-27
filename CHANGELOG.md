# Changelog

## Unreleased

### Fixes

- Heater target temperatures read 0.15 °C high (20.2 instead of 20.0)
  because kelvin was converted with 273 instead of 273.15. Targets now
  read back in 0.5 °C steps and are written the way the Dyson app writes
  them. (upstream #39)
- Moving the temperature slider while a Hot+Cool was in Cool mode
  switched it to Heat. In Cool mode only the target is updated now.
  (upstream #133)
- Filter life and next deep clean sensors now have a state class, so
  Home Assistant keeps their long-term statistics. (upstream #316)

### Connection recovery (from upstream PR #349 by dfiore1230)

- A discovered device that fails to connect is retried every 30 seconds
  instead of staying unavailable until Home Assistant restarts.
- After a dropped connection recovers, the integration asks the device
  for fresh state and sensor data.
- Entities show as unavailable while the device is disconnected.
- New **Reconfigure** option on a device entry to set or clear its IP
  address without removing the device.

### Address safeguard

- The address of the last successful connection is saved on the entry
  and tried first on the next start.
- A different address announced over mDNS no longer takes over a working
  connection. It is used only after the current address has stopped
  answering for 30 seconds, and a warning is logged.

## 1.9.1

Hardening release from a security review of the integration, its
dependencies and the CI workflows. The review found no critical or high
severity issue. No new features, and no change for setups that already
work.

### Security hardening

- Setup forms mask the Wi-Fi password, the MyDyson password and the
  manually entered device credential, and no longer echo them back when
  a step is shown again after an error.
- The manually entered serial and the optional host are validated. A
  serial with MQTT wildcards or a host that is not an IP address or
  hostname is rejected before any connection is attempted.
- The connection test during setup now runs off the event loop and is
  closed afterwards. It used to freeze Home Assistant for up to 30
  seconds on an unreachable address, and left a second MQTT session open
  (which kept re-sending the device credential) until the next restart.
- A malformed MQTT message can no longer end the device connection and
  leave entities on stale state.
- `set_angle` only accepts 5 to 355 degrees.
- GitHub Actions are pinned to commit SHAs, run with a read-only token,
  and are kept current by Dependabot.

## 1.9.0

Brings in the remaining upstream pull requests that work with the
current libdyson-neon release (1.6.0), plus two library fixes applied in
the integration because no new library release exists.

### New devices

- Dyson HushJet Purifier Compact (HJ10): fan control, night mode,
  PM 2.5/PM 10 and filter life. By @mike-nott (upstream #321), tested on
  a real unit by the author.
- Dyson Cool CF1 desk fan: fan control with oscillation, night mode,
  auto mode and sleep timer. Ported from libdyson-neon #38 by Marcus
  Renheim, verified on a real CF1 by the author.

### New controls

- Sleep Timer number (0 turns it off), plus Auto Mode and Oscillation
  switches, so these can be used from dashboards without services.
  By @kedube (upstream #341)
- The fan icon now follows the power state and preset (off, auto,
  normal). The preset values are still "Auto" and "Normal", so
  automations keep working. Based on @bergmo1's upstream #319.

### Fixes

- MyDyson account login uses the Dyson app's User-Agent. Since October
  2026 the API rate limits (HTTP 429) the one libdyson-neon 1.6.0 sends.
  From libdyson-neon #41 by Mirco Stege.

### Not included yet

- Filter replacement and water tank binary sensors (upstream #332), and
  the Hot+Cool oscillation mode and target entities (upstream #341). Both
  need libdyson-neon changes that are not in any release.

## 1.8.0

First release of this maintained fork of
[libdyson-wg/ha-dyson](https://github.com/libdyson-wg/ha-dyson), based on
upstream v1.7.0. It collects fixes that were sent upstream as pull requests
but never merged. Thanks to everyone who wrote them.

Requires Home Assistant 2025.1 or newer. Tested against 2025.1 and 2026.12.

### Home Assistant compatibility

- Robot vacuums use `VacuumActivity`, so they keep working on Home Assistant
  2026.1 and later. By @mrbirl and @kedube (upstream #313, #341)
- Removed the vacuum `BATTERY` feature and `battery_level` property, which
  stopped working in 2026.8. Battery level is still reported by the Battery
  Level sensor. By @jubepue (upstream #338)
- Climate entities use the `native_*` temperature properties introduced in
  Home Assistant 2026.11, with a fallback for older releases. By @petervk
  (upstream #345)
- Removed the deprecated `CONN_CLASS_LOCAL_PUSH` from the config flow.
  By Αλέξης Αραπατσάκος and @petervk (upstream #344, #345)
- Replaced the deprecated `CONCENTRATION_*` units with `UnitOfDensity` and
  `UnitOfRatio` on Home Assistant 2026.7 and later. By @tjbaugh3760
  (upstream #334)

### Fixes

- Devices whose cloud product type includes a variant (438K, 438M, 527K,
  527M, 358E, ...) are set up with the right MQTT topic again, instead of
  timing out. 527M devices no longer use the 527K topic. By @willvanwazer and
  @amorabito (upstream #317, #320; fixes upstream issue #288). Devices that
  failed to set up before need to be added again.
- Climate entities now refresh current temperature and humidity when new
  sensor readings arrive. By @SenatorMatt (upstream #335)
- Turning on oscillation now sweeps even when the stored angles are equal or
  invalid, using a 90 degree sweep centred ahead. By @MillerWDJr
  (upstream #330)
- `dyson_local.set_timer` accepts 0 to clear the timer and rejects values
  above 540 minutes. By @dajiaohuang (upstream #340)

### Project

- Repository metadata (codeowners, documentation, issue tracker) now points
  at this fork.
- Added unit tests and a test workflow covering the oldest and newest
  supported Home Assistant releases.
