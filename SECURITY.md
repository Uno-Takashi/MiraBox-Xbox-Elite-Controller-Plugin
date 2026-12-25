# Security policy

Please report a security problem privately through
[GitHub's private vulnerability reporting](https://github.com/Uno-Takashi/MiraBox-Xbox-Elite-Controller-Plugin/security/advisories/new)
instead of a public issue. Expect a first answer within a week.

The plugin runs locally as the signed-in user and opens no network ports: its only connection is to MiraBox Stream Dock's
local WebSocket. It makes no internet requests and holds no credentials. It reads what the operating system already knows
about paired Xbox controllers (Windows: four read functions of `cfgmgr32.dll`; macOS: `system_profiler`), listed in
`specs/001-controller-battery/contracts/controller.md`. It opens no connection to the controller and sends nothing to it.
Logs hold the model, the percentage and the state only. When you choose a controller, Stream Dock's settings on your
computer hold the first 8 digits of a hash of its Bluetooth address, not the address; treat that id as private, because
someone who knows the maker's part of the address could find the rest by trying.

Release builds are made by GitHub Actions from tagged commits; each release lists the SHA-256 of its files and
carries build provenance attestations.
