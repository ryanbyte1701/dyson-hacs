# Changelog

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
