# Changelog

All notable user-facing changes to this project are recorded here.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and
versions follow [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.4.12] - 2026-12-31

### Fixed

- Block the PassWall2 Fastly preview when Xray cannot validate the required `FASTLY` geodata entry. Recheck it before applying the preview.
- Check the Fastly, Reddit and CNN domain entries and require matching `geosite.dat` files for PassWall2 and Xray MITM. Preview and apply now explain the mismatch before changing routing. The comparison covers the whole file, including unrelated entries.
- Verify the active PassWall2 proxy and its listener after restart. Restore the previous routing if the proxy fails to start even when PassWall2 reports success.
- Avoid downloading the OpenWrt SDK twice. The APK and IPK builds check the bundled SDK version and tools in the pinned images for 25.12.5 and 24.10.8 and record which SDK they used.

## [0.4.11] - 2026-12-28

### Fixed

- After a failed APK install or upgrade, report the installed core and LuCI versions separately. This makes partial upgrades visible and distinguishes missing packages from an unreadable package database.
- Explain why Xray refuses to start when a saved `geoip:fastly` rule needs a missing `FASTLY` entry in `geoip.dat`. The diagnostic preserves saved rules and points to compatible geodata or the explicit IP ranges in the packaged example.
- Fix APK and IPK builds when the default OpenWrt mirror rejects SDK downloads. Both workflows use `downloads.openwrt.org`, verify the OpenWrt signature and SDK checksum, and run formatting checks in a private checkout owned by the build user.

### Compatibility

- Standalone setup and restart passed in isolated OpenWrt 25.12.5 with PassWall2 26.12.1 installed and disabled. The test used its packaged default configuration with installation scripts suppressed. PassWall2 stayed disabled and its settings were unchanged.

## [0.4.10] - 2026-12-26

### Fixed

- Use a private temporary JSON file for certificate validation so Xray 26.11.9 can read the candidate during setup.
- Use Fastly's published IPv4 and IPv6 ranges in the default Xray rules so fresh setup works with stock OpenWrt geodata that lacks `geoip:fastly`.

### Compatibility

- Upgrades preserve existing routing rules. If a saved rule still uses `geoip:fastly`, Xray needs a geodata file containing that entry. The new Fastly ranges apply only to the supplied default configuration.
- The optional PassWall2 Fastly selector still uses `geoip:fastly` and requires compatible geodata.
- Isolated OpenWrt 25.12.5 tests covered fresh setup and restart with stock Xray and geodata, both without PassWall2 and with a disabled configuration fixture.

## [0.4.9] - 2026-12-24

### Fixed

- Preserve an existing pending `.apk-new` configuration through signed APK installs and upgrades, including a protected backup and verified recovery after package writes.
- Identify the failed APK stage and report supported transport, trust and dependency causes without exposing raw package-manager output.
- Keep pull-request fixture tests independent of the hosting workflow's manual gate and evidence settings.

### Compatibility

- Isolated OpenWrt 25.12.7 tests covered fresh and repeat installs plus upgrades using synthetic state. The published build target remains 25.12.5 pending a coordinated target change.
- No 25.12.7 hardware or browser validation is claimed.

## [0.4.8] - 2026-12-22

### Fixed

- Let the LuCI dashboard cards stack on phones and use two columns on tablets.
- Restore LuCI backend registration on OpenWrt 24.10 by using BusyBox to
  create private temporary directories for certificate imports and routing previews.
- Download the installer with curl first and fall back to wget if curl is unavailable or fails.
  Discard partial downloads and verify the same pinned checksum before execution.
- Fetch the feed public key with curl first. If curl is missing or encounters a
  transport error, try wget or uclient-fetch with a network timeout. Discard
  partial downloads and stop on a key checksum mismatch before updating the feed.
- Preserve existing feed settings on early failures even when the calling
  shell exports a stale rollback flag.

### Compatibility

- Targets OpenWrt 25.12 with APK. A clean installation still needs access
  to the signed OpenWrt feeds for missing dependencies, including curl.
- The installer was exercised in isolated OpenWrt userspace with signed
  v0.4.7 packages. Hardware and v0.4.8 package validation remain separate.

## [0.4.7] - 2026-12-20

### Fixed

- Keep the installer checksum command intact across PowerShell, macOS and
  Linux shells. Verify the download in a private temporary directory.
- Limit APK installation to the signed project feed and, when needed,
  configured official base, packages and LuCI feeds for the current release
  and architecture. Unrelated feed failures no longer block installation.

### Compatibility

- This release targets OpenWrt 25.12 with APK. Follow the versioned command
  in the README and verify the checksum before running the installer.
  The command tests used simulated routers. No live hardware test was run.

## [0.4.6] - 2026-10-07

### Fixed

- Show unknown MITM service status as Unknown rather than Stopped in LuCI
  summaries and routing guidance, while still requiring a confirmed running
  service for MITM-dependent routing previews.

### Compatibility limitations

- The release target remains OpenWrt 25.12/APK-only: no IPK release assets or
  default public signed OpenWrt 24.10 feed. IPK builds and the opkg installer
  remain groundwork, not native 24.10 runtime or hardware qualification.

## [0.4.5] - 2026-09-26

### Added

- Add an OpenWrt 24.10 IPK build lane for `xray-mitm` and
  `luci-app-xray-mitm`, using the official 24.10.8 SDK for
  `aarch64_cortex-a53` with package and dependency checks.
- Add a dual-backend installer that detects matching OpenWrt 25.12/APK and
  24.10/opkg release/package-manager pairs and rejects mismatched pairs.
- Add a fail-closed opkg installation path requiring an explicit HTTPS feed,
  a SHA-256-pinned `usign` public key, and enabled signature checking. Limit
  installation and upgrades to the two project packages, preserve unrelated
  feed entries, and restore the previous key/feed/keep-file state on failure.

### Changed

- Improve PassWall2 capability detection and make inspection of incomplete,
  unsupported, and legacy routing rules more accurate.
- Improve setup and dashboard readiness reporting across service, certificate,
  and routing prerequisites.
- Improve installer package-manager and OpenWrt release checks while keeping
  the documented public feed target at OpenWrt 25.12/APK.

### Compatibility limitations

- The public v0.4.5 release remains OpenWrt 25.12/APK-only. It does not include
  IPK release assets or a default public signed OpenWrt 24.10 feed.
- The 24.10 IPK build and opkg installer work is compatibility groundwork,
  not a public support declaration. Native 24.10 runtime, hardware, and
  package rollback qualification remain unproven; installer feed-state
  restoration is not proof of installed-package rollback. See the
  [compatibility contract](https://github.com/duuuude/xray-mitm-openwrt/blob/v0.4.5/docs/OPENWRT_COMPATIBILITY.md) for the evidence
  boundaries.

## [0.4.4] - 2026-09-13

### Changed

- Lock the dashboard and show elapsed progress while PassWall2 routing changes
  are applied and verified, so users do not start a second transaction while
  the router is restarting.
- Detect the router's OpenWrt release and APK package manager before applying
  installer support policy; accept official 25.12.x releases while keeping
  unvalidated release families out of scope.
- Keep only the three newest project installer backups and point post-install
  guidance to the Basic setup and routing flow.
- Retain only the three newest completed PassWall2 routing activation results
  while preserving live activation state for safe browser polling.
- Remove unused upstream metadata and inherited ad-blocking and Khan Academy
  rules from the packaged Xray sample, and document the retained DNS and
  service routing policy.

## [0.4.3] - 2026-09-12

### Added

- Add a separate Google Meet web and signaling route under MITM-Compatible
  Services for `meet.google.com`, `meetings.googleapis.com`,
  `hangouts.googleapis.com`, `meetings.clients6.google.com`, and
  `stream.meet.google.com`. Meet media may use UDP or separate media IPs, so a
  real call should be tested before relying on MITM for media traffic.

### Fixed

- Keep routing recovery tests within a bounded time margin when PassWall2 takes
  longer than usual to restart during an apply operation.

### Changed

- Rewrite the English and Persian README files as concise beginner-first guides,
  and add separate advanced-usage and security references.
- Replace the long Basic and Advanced dashboards with PassWall2-style tabs.
  Switching tabs is immediate and shows only the selected section without
  reloading the LuCI page.
- Add a shared PassWall2-style status strip to both Basic and Advanced Overview,
  showing MITM, PassWall2 routing, and certificate readiness at a glance.
- Show the application version beside the dashboard title for easier support and
  update checks.

### Fixed

- Load the dashboard state helper through LuCI's dependency-injection directive
  instead of the unavailable CommonJS `require()` function.
- Make the overview smoke test emulate LuCI dependency injection and reject
  runtime `require()` calls before a package is built or released.

## [0.4.2] - 2026-09-11

### Fixed

- Fixed the LuCI overview page failing with `state is not defined` after the
  v0.4.1 state-module constructor fix.
- Added an overview-module smoke test that exercises the LuCI state dependency
  during module loading and setup-guide rendering.

## [0.4.1] - 2026-09-11

### Fixed

- Fixed the LuCI dashboard startup error caused by the shared frontend state
  module returning an invalid constructor.
- Added regression coverage for loading the shared state module through LuCI's
  baseclass module contract.

## [0.4.0] - 2026-09-11

### Added

- Added a small frontend state model with Node-based tests for PassWall2
  selection, routing presets, route status, and setup progress.
- Added an idempotent Quick Setup backend that preserves existing configuration
  and certificate state, recovers interrupted certificate work first, starts the
  service, and enables automatic startup.
- Added a product-level setup status contract for certificate, service,
  PassWall2, routing, recovery, and explicitly unchecked health state.
- Added a supported `xray-mitmctl passwall2` command namespace for inspection,
  staged plans, apply, rollback, and recovery.

### Changed

- LuCI now reaches PassWall2 operations through the supported `xray-mitmctl`
  boundary, and obsolete routing request arguments were removed.
- The Simple dashboard now presents PassWall2-style grouped routing controls,
  readable destinations, rule status, and a direct view of the managed rules.
- The PassWall2 routing assistant now uses clearer rule headers, destination
  status, and PassWall2-style selectable rows with aligned native checkboxes.
- LuCI now opens in a beginner-focused Simple view for automatic setup,
  public-certificate download, PassWall2 prerequisites, recommended routing,
  and status checks, while retaining every existing control under Advanced.

## [0.3.0] - 2026-09-10

### Changed

- Documented the local branch, router test, pull request, and signed release workflow.
- GitHub Releases now use the matching changelog section as their release notes.
- Reworked the LuCI page around a four-step beginner setup guide and a simpler
  three-step PassWall2 routing assistant.
- PassWall2 nodes now use readable remarks and protocol details in selectors;
  internal UCI IDs are shown only when a node has no name.
- Added a recommended routing preset, aligned route cards, plain-language rule
  descriptions, an advanced-options disclosure, and clearer review/apply states.
- The four-step panel now identifies first-time setup separately from the
  preserved configuration shown after an update.
- Managed PassWall2 rules now use descriptive names, list their exact domain
  scope in LuCI, and keep checkboxes beside their text across LuCI themes.
- Changing any routing choice now invalidates the old preview immediately so a
  stale transaction cannot be applied accidentally.
- Routing inspection now reports whether the localhost MITM SOCKS node is ready,
  reusable, or will be created when MITM routing is selected.
- Consolidated routing into three ordered rules: **VPN Overrides**,
  **MITM-Compatible Services**, and **Regional Direct Access**. Checkboxes now
  add domain bundles to these rules instead of creating separate rules.
- Added optional Meta website and Fastly-backed website bundles, disabled by
  default until they are tested on the target devices.
- The first three-rule preview removes obsolete package-managed rules while
  preserving recognized user-created legacy rule definitions.

### Fixed

- PassWall2 refuses to apply an MITM route while the standalone MITM service is
  stopped, preventing traffic from being sent to an unavailable local SOCKS
  listener.
- PassWall2 child processes no longer inherit the routing transaction lock.
- LuCI explains the stopped-service requirement and disables unsafe previews.
- Saved routing choices are derived from aggregate rule contents and the VPN
  selector prefers the active VPN Overrides assignment.
- Google Account routing can be selected independently of the Gemini bundle.
- Identical repeated previews no longer report a change only because of
  PassWall2's one-shot flush marker.

## [0.2.2] - 2026-09-09

### Fixed

- The one-command installer now upgrades existing `xray-mitm` and
  `luci-app-xray-mitm` installations to the current signed-feed versions.
- Updates remain limited to the two project packages and their required dependencies.

## [0.2.1] - 2026-09-09

### Fixed

- PassWall2 routing previews now preserve the selected nodes and managed-rule choices.
- Preview staging now produces an applicable private UCI delta without modifying the
  saved PassWall2 configuration.
- PassWall2 node labels use available remarks and protocol details instead of opaque
  section IDs where possible.
- Managed-rule checkboxes are aligned with their labels in LuCI.

## [0.2.0] - 2026-09-09

### Added

- Authenticated APK installation and repeatable updates through a signed project feed.
- A checksum-pinned public one-command installer for macOS, Windows, and router shells.
- Protected GitHub Actions publishing for signed feed metadata, packages, Pages, and
  GitHub Release assets.

### Fixed

- Release checksum filenames now match GitHub's uploaded APK asset names.

## [0.1.0] - 2026-09-06

### Added

- Standalone Xray MITM Domain Fronting service packaging for OpenWrt.
- LuCI service, certificate lifecycle, health-check, and optional PassWall2 controls.
- English and Persian installation and operating instructions.

[Unreleased]: https://github.com/duuuude/xray-mitm-openwrt/compare/v0.4.12...HEAD
[0.4.12]: https://github.com/duuuude/xray-mitm-openwrt/compare/v0.4.11...v0.4.12
[0.4.11]: https://github.com/duuuude/xray-mitm-openwrt/compare/v0.4.10...v0.4.11
[0.4.10]: https://github.com/duuuude/xray-mitm-openwrt/compare/v0.4.9...v0.4.10
[0.4.9]: https://github.com/duuuude/xray-mitm-openwrt/compare/v0.4.8...v0.4.9
[0.4.8]: https://github.com/duuuude/xray-mitm-openwrt/compare/v0.4.7...v0.4.8
[0.4.7]: https://github.com/duuuude/xray-mitm-openwrt/compare/v0.4.6...v0.4.7
[0.4.6]: https://github.com/duuuude/xray-mitm-openwrt/compare/v0.4.5...v0.4.6
[0.4.5]: https://github.com/duuuude/xray-mitm-openwrt/compare/v0.4.4...v0.4.5
[0.4.4]: https://github.com/duuuude/xray-mitm-openwrt/compare/v0.4.3...v0.4.4
[0.4.3]: https://github.com/duuuude/xray-mitm-openwrt/compare/v0.4.2...v0.4.3
[0.4.2]: https://github.com/duuuude/xray-mitm-openwrt/compare/v0.4.1...v0.4.2
[0.4.1]: https://github.com/duuuude/xray-mitm-openwrt/compare/v0.4.0...v0.4.1
[0.4.0]: https://github.com/duuuude/xray-mitm-openwrt/compare/v0.3.0...v0.4.0
[0.3.0]: https://github.com/duuuude/xray-mitm-openwrt/compare/v0.2.2...v0.3.0
[0.2.2]: https://github.com/duuuude/xray-mitm-openwrt/compare/v0.2.1...v0.2.2
[0.2.1]: https://github.com/duuuude/xray-mitm-openwrt/compare/v0.2.0...v0.2.1
[0.2.0]: https://github.com/duuuude/xray-mitm-openwrt/compare/v0.1.0...v0.2.0
[0.1.0]: https://github.com/duuuude/xray-mitm-openwrt/releases/tag/v0.1.0
