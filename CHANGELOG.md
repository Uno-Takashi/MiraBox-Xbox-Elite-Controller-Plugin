# Changelog

All notable changes to this project are documented in this file. The format is based on
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to
[Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.1.0] - 2026-12-26

The first version.

### Added

- Controller battery, on knobs (the control bar) and keys: the percentage, a bar and the connection state of an Xbox
  Elite Wireless Controller Series 2 over Bluetooth, with pictures for off (with the time), unknown, not found and read
  error.
- A press reads again; a turn chooses the controller when several are paired.
- Themes White (default), Colour when the battery is low, and Green.
- Read-only on Windows through the operating system's device properties; a macOS reader that is not tested on a Mac.

### Tested

- On the device: Stream Dock 3.10.206 on Windows 11 with an N4 Pro E and an Elite Series 2 (`0B22`), on a knob: off, on and
  off again, the percentage against Windows' Bluetooth settings, and the looks.
- Not yet tried: during a game, an idle controller going to sleep while the plugin runs, after a PC restart, with
  Bluetooth switched off, several controllers. macOS: built and smoke-tested by CI only.

[Unreleased]: https://github.com/Uno-Takashi/MiraBox-Xbox-Elite-Controller-Plugin/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/Uno-Takashi/MiraBox-Xbox-Elite-Controller-Plugin/releases/tag/v0.1.0
