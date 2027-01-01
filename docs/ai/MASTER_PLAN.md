# Xray MITM OpenWrt — Master Plan

Milestone roadmap last audited on 2027-01-01.

This plan is based on the actual canonical repository, not on an earlier plan
or historical checkout.

## Authority and review baseline

The authoritative source is:

- Repository: `https://github.com/duuuude/xray-mitm-openwrt.git`
- Public branch: `main`
- Review/audit baseline: `746456c52c7aba94146bb1a22b25a9a2d66d7374`, observed
  on main after PR #142.
- Published package baseline: [v0.4.12](https://github.com/duuuude/xray-mitm-openwrt/releases/tag/v0.4.12),
  `0.4.12-r1`, for OpenWrt 25.12/APK.
- Canonical clone root: `<repo-root>`
- Temporary task worktrees: `<workspace-root>/worktrees/`

This public plan intentionally contains no personal filesystem path, live
checkout-status claim, local branch/worktree inventory, or local-only commit
identifier. Every agent must verify the live repository path, branch, commit,
remotes, upstream, and status before acting.

Use one canonical clone for repository work and create isolated task worktrees
only under `<workspace-root>/worktrees/`. Any destructive cleanup must follow
the safety rules in `AGENTS.md`; ambiguous work is not removed automatically.

## Published milestone — v0.4.12 published on 2027-01-01

The verified signed tag resolves to `e8ea1ac0777d767c3947f6fdf44a2a3e0aade7c7`.
[PR #141](https://github.com/duuuude/xray-mitm-openwrt/pull/141) reconciled
the roadmap after candidate validation. Preflight passed on that merge.
The [APK build](https://github.com/duuuude/xray-mitm-openwrt/actions/runs/53137026564)
and [IPK build](https://github.com/duuuude/xray-mitm-openwrt/actions/runs/53137026608)
passed and their artifacts were verified. The [publisher](https://github.com/duuuude/xray-mitm-openwrt/actions/runs/53158226237)
promoted the APK pair. All 14 release assets matched GitHub digests and
all 15 Pages files matched the signed audit. The SDK verified the index
with the committed public key. The IPK build remains compatibility evidence.

In isolated OpenWrt 25.12.5, the published installer passed a fresh install
using wget fallback and a repeat install using curl through a local HTTPS
mirror. Configuration survived and the service stayed disabled.
[PR #142](https://github.com/duuuude/xray-mitm-openwrt/pull/142) updated
both guides and CI. The [portability checks](https://github.com/duuuude/xray-mitm-openwrt/actions/runs/53161321389)
passed on macOS, Windows and Ubuntu. All six public commands matched the
release URL, checksum and tested bootstrap.

## Previous milestone — v0.4.11 published on 2026-12-29

The signed tag resolves to `28e29bdd838ff9d860021035b1656304a25cc48b`.
[PR #134](https://github.com/duuuude/xray-mitm-openwrt/pull/134) reconciled
the roadmap before signing. Preflight passed on that merge. The
[APK build](https://github.com/duuuude/xray-mitm-openwrt/actions/runs/52535333948)
and [IPK build](https://github.com/duuuude/xray-mitm-openwrt/actions/runs/52535333906)
passed and their artifacts were verified. The [publisher](https://github.com/duuuude/xray-mitm-openwrt/actions/runs/52549896868)
promoted the APK pair. All 14 release assets and 15 Pages files matched
the signed audit. The SDK verified the public index with the project key.
The IPK build remains compatibility evidence for OpenWrt 24.10.8.

Isolated OpenWrt 25.12.5 used the published installer and a loopback HTTPS
mirror. A fresh install using wget fallback and a repeat install using curl
passed. Configuration survived and the service and boot links stayed disabled.
This test covered a disposable environment. The temporary AX4200 preview
below ended with restoration.

Two later merges changed the review process and installation instructions.
[PR #136](https://github.com/duuuude/xray-mitm-openwrt/pull/136) bound the
short review receipt to the assignment. Lead still reads the full report.
[PR #135](https://github.com/duuuude/xray-mitm-openwrt/pull/135) updated
both guides and CI. Its [portability checks](https://github.com/duuuude/xray-mitm-openwrt/actions/runs/52610497729)
passed on macOS, Windows and Ubuntu. All six public commands matched the
release download and the bootstrap tested in isolation. Neither merge
changed the published installer.

### Upgrade recovery and installed versions

[PR #125](https://github.com/duuuude/xray-mitm-openwrt/pull/125) set the
v0.4.11 priorities. [PR #126](https://github.com/duuuude/xray-mitm-openwrt/pull/126)
added separate installed core and LuCI version reporting after APK failures.
In isolated OpenWrt, five injected failures reported the old, mixed or new
pair as observed by APK. Explicit retries preserved the edited configuration
and pending file.

### Saved Fastly rules during upgrades

Two isolated ARM64 OpenWrt 25.12.5 containers upgraded from the signed
v0.4.9 pair to v0.4.10 using the published installer and a loopback mirror.
Both retained the saved JSON, UCI configuration, existing `.apk-new`,
fixture certificates and stock geodata. The protected backup contained the
original JSON, UCI configuration and pending file.

With the two `geoip:fastly` rules from the v0.4.9 sample, Xray 26.11.9
returned exit 23 before and after upgrade. It reported an illegal IP rule
and EOF while looking up `FASTLY` in `geoip.dat` from `v2ray-geoip`
`202610050438-r1`. The control using v0.4.10's explicit Fastly prefixes
passed validation before and after upgrade with the same geodata. These
checks covered configuration validation in disposable containers.

[PR #128](https://github.com/duuuude/xray-mitm-openwrt/pull/128) added
a targeted validation and startup message for the failed lookup. The
isolated saved-rule test retained exit 23 and refused startup before
service registration. The explicit-prefix control passed. The fixture
captured logger and procd calls and preserved the saved routing rules.

### Installed and disabled PassWall2

The [main APK build](https://github.com/duuuude/xray-mitm-openwrt/actions/runs/52344239692)
and [IPK build](https://github.com/duuuude/xray-mitm-openwrt/actions/runs/52344239525)
passed after PR #128. The isolated OpenWrt 25.12.5 test used the exact APK
pair from that build with a disposable local index. It installed PassWall2
26.12.1-r1 with package scripts suppressed and disabled its packaged
default. Standalone setup, certificate validation, stop and restart passed.
Xray resumed listening on loopback. PassWall2 stayed disabled with no boot
links or active service and byte-identical settings.

### Release preparation and SDK downloads

[PR #129](https://github.com/duuuude/xray-mitm-openwrt/pull/129) prepared
v0.4.11. The candidate passed both builds and isolated OpenWrt checks.
The owner approved the temporary AX4200 UI preview after restoration.
Preflight passed on main, but the [APK](https://github.com/duuuude/xray-mitm-openwrt/actions/runs/52394445233)
and [IPK](https://github.com/duuuude/xray-mitm-openwrt/actions/runs/52394445103)
builds failed during SDK setup on both attempts.

[Runner diagnostics](https://github.com/duuuude/xray-mitm-openwrt/actions/runs/52474570759)
found HTTP 401 for both checksum files and their signatures on the SDK
mirror. The official downloads host returned HTTP 200 for all four files.
Both builds now select that host explicitly and retain SDK verification.

### v0.4.11 preflight and main artifacts

[PR #130](https://github.com/duuuude/xray-mitm-openwrt/pull/130) fixed
SDK downloads and gave the SDK a private writable checkout for its Git
and formatting checks. The owner accepted the verified independent review
for `5c54934` under a one-time exception after final delivery failed.
The merge matched the reviewed tree. Package sources, the installer and
the changelog matched the PR #129 candidate.

Release preflight passed on `8515a85` with 397 Python tests, frontend
checks and syntax checks. The [APK push build](https://github.com/duuuude/xray-mitm-openwrt/actions/runs/52492652712)
for OpenWrt 25.12.5 and the [IPK push build](https://github.com/duuuude/xray-mitm-openwrt/actions/runs/52492652790)
for 24.10.8 verified the OpenWrt signatures and SDK checksums. Both
unsigned bundles contained core `0.4.11-r1` and LuCI `26.362.64868~bd1dea8`.
The package and evidence archives matched their GitHub digests. The APK
index, installer checksum and promotion checks passed.

These results apply to `8515a85`. The roadmap-only merge in
[PR #131](https://github.com/duuuude/xray-mitm-openwrt/pull/131) skipped
both package workflows. [PR #132](https://github.com/duuuude/xray-mitm-openwrt/pull/132)
added the SDK fix to the v0.4.11 changelog. Preflight passed on
`ff9c569` and both [APK](https://github.com/duuuude/xray-mitm-openwrt/actions/runs/52505927470)
and [IPK](https://github.com/duuuude/xray-mitm-openwrt/actions/runs/52505927416)
artifacts were verified. The changelog change left the roadmap stale.

[PR #133](https://github.com/duuuude/xray-mitm-openwrt/pull/133) added
the roadmap to both main push filters and updated the validator, tests
and evidence guidance. The owner accepted the verified review for
`866ab88` under a one-time exception after final delivery failed.
The merge preserved the package sources, installer and changelog.
The roadmap-only reconciliation now triggers both builds on main.
The publisher requires a successful APK push build for the exact tagged
main commit.

## Published milestone — v0.4.10 published on 2026-12-27

[PR #122](https://github.com/duuuude/xray-mitm-openwrt/pull/122) recorded
the candidate checks. The roadmap-only merge skipped both package builds.
[PR #123](https://github.com/duuuude/xray-mitm-openwrt/pull/123) clarified
the Fastly upgrade notes and aligned the IPK and APK triggers for changelog
updates on main. Preflight and both push builds passed on the signed release
commit `b9f18c6bb20fa76e0c777ec9705fbc23a650d431`.

The [publisher](https://github.com/duuuude/xray-mitm-openwrt/actions/runs/52153358198)
promoted the [APK build](https://github.com/duuuude/xray-mitm-openwrt/actions/runs/52129703937).
Both public APKs matched the build byte for byte. The OpenWrt SDK verified
the Pages index signature with the committed public key. The [IPK build](https://github.com/duuuude/xray-mitm-openwrt/actions/runs/52129703996)
remains compatibility evidence for 24.10.8.

The published installer passed a fresh install with wget fallback and a
repeat install with curl in isolated OpenWrt 25.12.5 using a local mirror.
Configuration survived the repeat install. The service and boot links
remained disabled. [PR #124](https://github.com/duuuude/xray-mitm-openwrt/pull/124)
updated both guides and CI. All six public commands matched the downloaded
installer and the payload tested in isolation. The [portability checks](https://github.com/duuuude/xray-mitm-openwrt/actions/runs/52164001383)
passed on macOS, Linux and Windows.

## Previous milestone — v0.4.9 published on 2026-12-24

[PR #113](https://github.com/duuuude/xray-mitm-openwrt/pull/113) set the
compatibility and installer priorities. The isolated 25.12.7 assessment
exposed a pending configuration overwrite. PR #114 isolated CI fixture
settings, PR #115 protected the existing `.apk-new`, and PR #116 added
stage-specific installer diagnostics. The 25.12.7 SDK and upgrade tests
used disposable higher versions. The production target remains 25.12.5.

[PR #117](https://github.com/duuuude/xray-mitm-openwrt/pull/117) prepared
the release at `5f30f8542053ba1775e223056eb1a0f85b0819e1`. The
[APK build](https://github.com/duuuude/xray-mitm-openwrt/actions/runs/51594576915)
and [signed publisher](https://github.com/duuuude/xray-mitm-openwrt/actions/runs/51619786581)
passed. Both public APKs matched the build. The live index verified with
the project key, and the installer matched the signed tag. [PR #118](https://github.com/duuuude/xray-mitm-openwrt/pull/118)
updated both guides. All six commands matched the release download.
Windows, Linux and macOS checks passed after a macOS queue cancellation.
Fresh and repeat installations passed on isolated 25.12.5 using a local
mirror, first with wget fallback and then curl.

### Isolated upgrade and startup findings — 2026-12-26

Each ARM64 OpenWrt 25.12.5 container started with signed v0.4.8 packages,
an edited UCI configuration and an existing mode-0600 `.apk-new`. The
public v0.4.9 installer ran against a loopback mirror of the signed feed.
A test wrapper returned errors at selected APK stages. All five failures
preserved both files, the pending file ownership and mode, and original
bytes in a mode-0600 backup. The project key, repository list, keep file
and APK world matched their starting state.

| Injected failure | Installed core | Installed LuCI |
| --- | --- | --- |
| Before index refresh, add or upgrade (three runs) | v0.4.8 | v0.4.8 |
| After a real core-only upgrade | v0.4.9 | v0.4.8 |
| After a real upgrade of both packages | v0.4.9 | v0.4.9 |

Feed recovery leaves completed package writes in place. A second installer
run in each post-write case converged on the v0.4.9 pair with both files
intact. The core-only case simulated a partial transaction using a separate
core upgrade. It did not interrupt a running APK process.

Fresh provisioning after a successful upgrade failed in both the absent
PassWall2 case and a synthetic disabled UCI configuration. Xray 26.11.9
rejected the temporary certificate validation file because its name lacked
a JSON extension. A disposable test using a private directory and
`config.json` reached a second error. The stock `v2ray-geoip` package
`202610050438-r1` could not resolve `geoip:fastly`. With a synthetic rule
substitution in the test container, Xray started and restarted on
`127.0.0.1:10808` in both cases. The disabled UCI fixture stayed intact.
The v0.4.9 default failed this setup test. The fixture covered
disabled configuration only. Installed PassWall2 and live traffic remain
outside this evidence.

### Startup fixes merged for the v0.4.10 candidate

[PR #120](https://github.com/duuuude/xray-mitm-openwrt/pull/120) fixed
both setup failures. The helper now validates a private temporary `config.json`.
The default uses Fastly's published prefixes in both IP rules. The reviewed
[APK build](https://github.com/duuuude/xray-mitm-openwrt/actions/runs/51963294136)
passed fresh setup, certificate validation and restart on isolated OpenWrt
25.12.5 with unchanged stock geodata. The tests covered absent PassWall2 and a
disabled UCI fixture. The v0.4.10 candidate passed its own package and browser checks.

### v0.4.10 preflight and builds — 2026-12-27

[PR #121](https://github.com/duuuude/xray-mitm-openwrt/pull/121) updated
the version, LuCI badge, changelog and roadmap. The reviewed APK pair
passed isolated startup and restart with stock geodata and Chromium checks.
The AX4200 session verified the badge and all eight panels, then restored
the original files and verified the baseline. The owner approved the UI.

The merged tree matched the reviewed candidate. Release preflight passed
on the PR #121 merge. The [APK](https://github.com/duuuude/xray-mitm-openwrt/actions/runs/52008899201)
and [IPK](https://github.com/duuuude/xray-mitm-openwrt/actions/runs/52008899222)
builds passed and both bundles matched their source and checksums. The core
APK was byte-identical to the tested candidate. The LuCI payload matched
after accounting for the build timestamp and derived package identifier.
These builds predated the release commit. The publisher used the later
exact push build from PR #123.

## Previous milestone — v0.4.8 published on 2026-12-23

The public installation path remains OpenWrt 25.12.x with APK.

- [PR #111](https://github.com/duuuude/xray-mitm-openwrt/pull/111) fixed
  responsive dashboard layouts and LuCI RPC registration on 24.10. Isolated
  ARM64 tests of the PR packages covered fresh and repeat installs on 25.12.5
  and 24.10.8, an APK upgrade from v0.4.7 and authenticated browser checks.
  Temporary AX4200 file staging passed UI review and restoration. The device
  retained v0.4.7 after restoration. No v0.4.8 package upgrade was tested on it.
- The signed release tag points to `c6ce74bef8cfbccfaeb6dd94d14eb39b2b04bbbb`.
  The [APK build](https://github.com/duuuude/xray-mitm-openwrt/actions/runs/51332465197)
  and [IPK build](https://github.com/duuuude/xray-mitm-openwrt/actions/runs/51332465251)
  passed. The [publisher](https://github.com/duuuude/xray-mitm-openwrt/actions/runs/51372305508)
  promoted the APK pair. The public index signature, package bytes and
  installer checksum were verified. An isolated 25.12.5 mirror test used
  those published bytes with wget fallback and then curl.
- [PR #112](https://github.com/duuuude/xray-mitm-openwrt/pull/112) updated
  all six English and Persian commands and their checks. The
  [portability workflow](https://github.com/duuuude/xray-mitm-openwrt/actions/runs/51377251335)
  passed on Windows, macOS and Ubuntu using simulated connections. A separate
  job verified the public download. The release source predates this guide update.

## Milestone reconciliation — 2026-10-04

**Public v0.4.5 is complete, not awaiting another release-preparation cycle.**
The [stable release](https://github.com/duuuude/xray-mitm-openwrt/releases/tag/v0.4.5)
was published at `2026-10-02T13:25:05Z`. Its signed tag resolves to
`abfefb879e8c1cab85a9aae0cc0703dc7358cfdb`, not the later audit baseline.
Publisher [37012087233](https://github.com/duuuude/xray-mitm-openwrt/actions/runs/37012087233)
succeeded after the signing-path and key-file-permission fixes in PRs #89/#90.
The dated release verification recorded strict index verification, matching
Release/Pages provenance and unchanged APK bytes from source run
`36974071377`; this documentation audit does not repeat signing or installation.
Live release metadata and the verified tag were refreshed on 2026-10-04.
The public release has APK assets and a signed 25.12 feed, **no IPK assets or
default public signed 24.10 feed**. Native 24.10/IPK runtime and hardware
qualification remain unproven; installer feed restoration is not package rollback.

| Completed milestone | Evidence / effect |
| --- | --- |
| [PR #91](https://github.com/duuuude/xray-mitm-openwrt/pull/91) | Merge `712dc494ed6d8c07c85f76d80753988a27fe55dc`: milestone-based roadmap freshness, a single Current state checkpoint, explicit bounded-monitor stop outcomes; no ceremonial plan update after every merge. |
| [PR #92](https://github.com/duuuude/xray-mitm-openwrt/pull/92) and [PR #93](https://github.com/duuuude/xray-mitm-openwrt/pull/93) | Structured handoff pilot, then normative review-v2 for new Git reviews; frozen assignment, structured report, exact source completion and receiving receipt. Existing v1 assignments are preserved, not replayed. |
| [PR #94](https://github.com/duuuude/xray-mitm-openwrt/pull/94) | Merge `6d106d18a510f7afacfb7eff8997e9cba6aec7cd`: changelog and existing release description explicitly record IPK/OPKG groundwork and its limitations; assets/tag unchanged. |
| [PR #95](https://github.com/duuuude/xray-mitm-openwrt/pull/95) | Merge `287a95c94e2f02664140a5a23431644e80a5122b`: stable exact-source **PR validation** for every PR to main; docs-only PRs skip SDK builds, while applicable package lanes and manual gates remain separate. |
| Main protection (Task B) | [Ruleset 24459086](https://github.com/duuuude/xray-mitm-openwrt/rules/24459086), read back active on 2026-10-04: main-only, PR required, strict/up-to-date **PR validation** from GitHub Actions app `15368`, deletion/non-fast-forward protection, no bypass actors. GitHub approval count is zero; independent review-v2 remains a separate procedural gate. Configuration is verified, not a claimed negative-operation test. |

Task C documentation reconciliation completed in
[PR #96](https://github.com/duuuude/xray-mitm-openwrt/pull/96); its factual
[issue #27](https://github.com/duuuude/xray-mitm-openwrt/issues/27) draft remains
unposted. The separately authorized disposable-key signing regression completed
in [PR #97](https://github.com/duuuude/xray-mitm-openwrt/pull/97), merged at
`2995312e51539630993baafb4310f98c036333e2`. The pinned-SDK native component
passed all nine tests for its candidate, and the exact-main component, APK and
IPK workflows succeeded. This is synthetic signing and build evidence, not
production signing, a new release or native 24.10 runtime qualification. The
local Docker Desktop non-owner key-read-denial test remains failed/not waived;
native Linux qualification does not repair that host isolation limitation.

## Milestone reconciliation — 2026-10-07

[PR #98](https://github.com/duuuude/xray-mitm-openwrt/pull/98) completed Task D:
unknown MITM service state is distinguished from explicitly stopped in LuCI
summaries and warnings; fail-closed routing/service-action guards are unchanged.
Its exact candidate `9db8434429526f108a58ec9611a4c858561f2e89` passed independent
whole-source review, applicable CI and receipt verification. Authenticated
running-state AX4200 UI staging and protected baseline restoration passed;
the owner accepted the captured layout. Isolated Chrome stopped/unknown fixtures
passed 9/9 with their separate report/receipts. These simulated states are not
genuine stopped/unknown AX4200 runtime evidence. Native package installation
and a new release were not performed. Merge `fd0cc483c42f8d8c0565eed5e72c219055532801`
and its APK/IPK builds passed. Do not replay those gates or manufacture an
outage/failure-injection requirement.

[PR #99](https://github.com/duuuude/xray-mitm-openwrt/pull/99) completed the
registered-chat routing guard at `20ca07b44e2afbf49d3c27e0927b543a545a239d`.
Its independent designated PR Reviewer review/receipt and exact-candidate checks
passed; the exact-main APK run `37583480020` succeeded. This is coordination and
build evidence, not signing, installation or publication evidence.

## Installer milestone — 2026-12-20

PR #100 prepared the published v0.4.6 release. PR #101 refined APK sidecar
validation. PR #102 fixed shell argument handling and restricted APK feed
selection. The Windows argument check, simulated macOS and Ubuntu installs,
and published v0.4.6 asset verification passed on the reviewed PR #102 head.
These checks do not establish native installation or recovery on hardware.
The owner requested v0.4.7 publication without contacting the router.

## Published installer and workflow milestones — 2026-12-22

- PR #103 prepared v0.4.7, published on 2026-12-21. PR #104 pinned both
  installation guides and the release download check to the same asset.
- PRs #105 and #106 added fallback for the command that downloads
  `install.sh`. The guides tried curl first and wget second. The v0.4.7
  script still exited if its first available feed-key downloader failed.
  PR #110 added feed-key transport fallback and partial-file cleanup for
  v0.4.8. The package manager still handles signed indexes.
- PR #107 scoped package builds to relevant files and cancels superseded
  PR checks. PR #108 adopted one owner conversation, independent temporary
  review alongside CI and a separate operator for authorized validation.
  See [WORKFLOW.md](WORKFLOW.md). These changes did not publish new packages.

## Historical merged and lab evidence through 2026-10-01

The following records retain their original candidate identities and evidence
limits. Their then-pending public-release statements are superseded by the
completed publication milestone above, not instructions to repeat publication.

- PR #62 exact candidate `047d08a1bb78b1d3492efacaf6d8f3535e22441e` was
  protected-signed as artifact `10697846012`, installed on the AX4200, tested
  with the guarded helper, rolled back through the trusted feed, and restored
  byte-for-byte. Post-merge 24.10/IPK and 25.12/APK verification both passed.
  The full helper install/remove lifecycle from a PassWall2-disabled,
  fallback-absent state and native 24.10/IPK runtime remain unproven.

- PR #61's build-once promotion path was merged in `main` as
  `12bf2d5a66f6ad381dbf21988ebf90e9e4bf4572`. The main build records exact
  source and package checksums; the protected tag workflow resolves, verifies,
  and reuses that artifact without rebuilding packages. A real protected tag
  publication remains an owner-gated release execution, not an unverified
  support claim.

- PR #63 merged this roadmap reconciliation as
  `4cddc4c7a8f03fd288c1d94cd4f43caa31aa6694`; it changed documentation only.

- PR #65 merged as `2c1b73015f5ff52e108c744123323a3079f5fa9c` from exact
  candidate `2f309c1bdd43f574f263d85e5cebde08e0f8ea06`. It added versioned,
  secret-free PR evidence and bound package checksums to that evidence. Exact
  candidate CI and both post-merge package builds passed. This proves the
  workflow/artifact path, not protected release publication or native
  24.10/IPK runtime behavior.

- PR #66 merged as `5da74654fa18c8ab2ab4f42d1ce086a1676e81da`; it reconciled
  this roadmap after PR #65. It changed documentation only.

- PR #67 merged as `395f1dde5caa6f82cccc7505b012ef9ffd7a7e07`. It added
  fail-closed task-status checks and verified direct delivery of complete
  reviewer reports, including response-shape tests. It changed project
  workflow and documentation, not product behavior.

- PR #68 merged as `24a7af1bf3ba109c470979c4ecd17af5ab73a951`; it reconciled
  this roadmap after PR #67 and recorded PR #66/#67 evidence. Documentation
  only.

- PR #69 exact candidate `be38d183de37ec4be025912c6be5b7647f01da58` merged
  as `6bc5b37387b0c5b02c9121f1a8d931d9717b7671`. Exact-head PR Evidence
  run [35924725216](https://github.com/duuuude/xray-mitm-openwrt/actions/runs/35924725216),
  APK run [35924725080](https://github.com/duuuude/xray-mitm-openwrt/actions/runs/35924725080),
  and 24.10 IPK run
  [35924725091](https://github.com/duuuude/xray-mitm-openwrt/actions/runs/35924725091)
  succeeded. The owner-authorized bounded AX4200 staging/check/restore test
  passed and verified restoration of the protected baseline by hashes; it
  installed no package and made no persistent router-configuration change.
  Both post-merge main package builds passed. This is bounded staging-helper
  evidence on the tested router, not native 24.10/IPK runtime support or a
  broader product-release claim.

- PR #70 merged as `0b64460182d6273094cb4446552918845a1eab41`; it reconciled
  the roadmap after PR #69 and retained the separate owner-gated protected
  release and native 24.10/IPK runtime gates.

- PR #71 merged as `935f173916b8a864614bf188193cfb3f673ab308`. It hardened
  task-status and reviewer-report handoff rules, including preventing
  self-targeted probes and treating safety/policy rejection as terminal. This
  is agent-process guidance and test coverage, not product-runtime evidence.

- PR #72 merged as `76398e234d3d6381c876682e2de142fa6c4e9aaa`. It added the
  repository-scoped Codex `network_access = true` setting for GitHub CLI and
  other authorized workspace commands. It does not add credentials or change
  application/package behavior. Its `.codex/config.toml` path is excluded by
  the existing package and PR Evidence workflow filters; no exact-commit
  workflow run was present in the 2026-09-25 audit.

- PR #73 merged as `1455399b7e0bd9dff19bbb98e03811b3b128c4d2`. It added
  bounded, immutable local Work-report handoffs and exact report/receipt
  verification. Its exact-candidate PR Evidence, APK, and 24.10 IPK checks
  passed. It improves agent coordination but does not change Codex task-history
  rendering or provide cross-device report synchronization.

- PR #74 merged as `1747a5d6ef8d1fe8db2868b33feadcbfa13679b7`. It established
  code-first operations and a bounded same-task continuation only after a
  verified usage-limit failure and elapsed reset. This is guidance-only and
  grants no additional merge, signing, release, or router authority.

- PR #75 merged as `0b3dbbef5dd3e3a7c7c093866aa2495ef7d0dcb9`. The complete
  `scripts/validate-release.sh` passed locally on this exact `main` commit,
  including the previously failing PassWall2 restart-recovery test. The
  post-merge APK workflow run
  [36193558094](https://github.com/duuuude/xray-mitm-openwrt/actions/runs/36193558094)
  also succeeded for this exact commit. No IPK workflow ran for this
  documentation-only change; these results do not prove a protected release,
  signed artifact, native 24.10/IPK runtime, or router behavior. The earlier
  full-validator failure's root cause remains unknown; the current exact-main
  full run satisfies the green-validator prerequisite without explaining that
  earlier failure.

- PR #76 merged as `e15966435975f5509ab19d6c93d84a00af039bd2`; it reconciled
  this roadmap after the validator pass recorded for PR #75. Documentation
  only; it added no package, router, or release evidence.

- PR #77's exact reviewed candidate `ecd32edf3e3808cc91debb3eb3b5784d0ec8d941`
  was squash-merged as `a3bf576c5a52682e6844fe0f9d14767665dfa112`. It prepares
  v0.4.5 metadata and user-facing version labels. Exact-candidate PR Evidence
  run [36269627949](https://github.com/duuuude/xray-mitm-openwrt/actions/runs/36269627949),
  APK run [36269627890](https://github.com/duuuude/xray-mitm-openwrt/actions/runs/36269627890),
  and 24.10 IPK run
  [36269627892](https://github.com/duuuude/xray-mitm-openwrt/actions/runs/36269627892)
  all succeeded. The candidate's source tree is identical to the merged main
  tree. Post-merge APK run
  [36273118365](https://github.com/duuuude/xray-mitm-openwrt/actions/runs/36273118365)
  and 24.10 IPK run
  [36273118289](https://github.com/duuuude/xray-mitm-openwrt/actions/runs/36273118289)
  also succeeded for exact main `a3bf576c5a52682e6844fe0f9d14767665dfa112`.
  The main APK artifact digest is
  `sha256:727cacc6b2876d233f12aad6915d90cf5390d04836c99f5dc490d826daf28117`;
  its local promotion-artifact verification passed. At the 2026-09-27 audit,
  no `v0.4.5` tag or published release existed; these results are build and
  source-validation evidence, not protected signing, installation, or release
  evidence.

- PR #78 merged as `5b2924ebd0b36a812fbf79c3b93f4f07ba6b902d`; it reconciled
  the v0.4.5 roadmap after PR #77. Documentation only. It did not create a
  signing workflow or perform signing, installation, or publication.

- PR #79 merged as `9f13a53823988b221bbe6f607d93966c15304a54`. It added the
  local-only, fail-closed v0.4.5 lab signer, pinned to a previously successful
  main APK artifact and limited to signing `packages.adb`; it does not rebuild
  or publish packages. Exact-candidate PR Evidence, APK, and 24.10 IPK runs
  `36324776417`, `36324776457`, and `36324776476` succeeded. The merge added
  tooling only; it did not itself perform signing or installation.

- PR #80 merged as `e3cf035b671682051ec1a71f35598d3dd3275519`. It corrected
  the local signer to invoke the APK tool at its actual path in the pinned
  SDK image. Exact-head APK run `36615662307` succeeded. It did not itself
  perform signing, installation, or publication.

- PR #81 merged as `f7fb4d5f4396562d096490e2190b8e8f90ec4352`. It runs the
  signer checksum check from the correct directory and scopes the
  untrusted-input option to the local signing flow while retaining strict
  post-sign verification. Exact-head APK run `36626686675` succeeded. Its
  changes did not sign or publish a package.

- PR #82 merged as `8e8c6c550f0436fc4cfb51a0ce2659b7646e2ad9`. It replaced
  the stale version-labeled dashboard image with a genuine current capture
  framed to omit version-specific UI, and updated both README languages to
  reference the same version-neutral image. Exact-candidate PR Evidence
  succeeded; package builds were not applicable to the docs/media-only diff
  under the existing path filters.

- PR #83 merged as `1bd31d2a15a29571f1632ab9792212d0f7690f7b`. It reconciled
  the v0.4.5 roadmap after the private lab validation and retained the
  separate signer, router-health, and release gates. Documentation only.

- PR #84 merged as `955f1a9d536b7641047659653bc6a034cd2de760`. It added only
  `docs/ai/MASTER_PLAN.md` to the existing APK workflow's `push` and
  `pull_request` path filters, so roadmap-only changes can receive exact-SHA
  APK builds without broad documentation triggers or weaker publisher checks.
  Exact-head APK run `36753067140` and post-merge `push` run `36758484527`
  succeeded. The post-merge run produced artifact `11119476594`,
  `xray-mitm-openwrt-25.12.5-aarch64_generic-955f1a9d536b7641047659653bc6a034cd2de760`,
  with GitHub artifact digest
  `sha256:8362ee5558655375531f886cc5f4d6d0db5332899128858d38a88e6164fc4c25`;
  it expires `2026-10-30T18:58:15Z`. This is an unsigned CI artifact, not a
  signed package or release.

- PR #85 merged as `c5fb835e2b6b862f6a1667441b3fcb8d1f51b0a7` from exact
  candidate `d512dd395188410b5d87119f6b7f0b3000cf099a` and base
  `955f1a9d536b7641047659653bc6a034cd2de760`. It reconciled this plan after
  PR #84 and changed documentation only. Exact-head PR Evidence run
  `36779671990` and Build OpenWrt APKs run `36779671918` both succeeded. The
  PR description records 14/14 roadmap-state tests and `scripts/check-pr.sh`
  passing; Markdown link/render validation was unavailable. No signing,
  router/browser mutation, tag, or publication occurred.

- PR #86 merged as `f1f8e380ebf56dee01546da15206796077a36d97` from exact
  candidate `5179e3bf68f5baf13e85ff8f3cc8bf47a698e528` and base
  `c5fb835e2b6b862f6a1667441b3fcb8d1f51b0a7`. It updated the local-only lab
  signer and its documentation/tests to pin artifact `11130096816` from
  successful main APK run `36783895086`, source commit
  `c5fb835e2b6b862f6a1667441b3fcb8d1f51b0a7`, artifact name
  `xray-mitm-openwrt-25.12.5-aarch64_generic-c5fb835e2b6b862f6a1667441b3fcb8d1f51b0a7`,
  GitHub digest
  `sha256:faaef49365a1715cc7393025c108cde471d3d96d5603f3ffb0d253423c983c4c`,
  and exact package checksums. Exact-head PR Evidence run `36788002962` and
  Build OpenWrt APKs run `36788002984` succeeded. The independent exact-head
  source review was APPROVE with no findings; its immutable report and receipt
  ACK were verified. The PR records that no private key was accessed, no
  signature was produced, and nothing was uploaded, installed, tagged,
  released, or published. GitHub branch-protection requirements were not
  readable to the integration (HTTP 403), so whether a formal GitHub review
  approval was required was not established.

- The post-merge `push` APK run `36846968317` succeeded for exact current
  `main` `f1f8e380ebf56dee01546da15206796077a36d97`; both `validate` and
  `build` jobs succeeded. It produced unsigned APK artifact `11155320761`,
  named
  `xray-mitm-openwrt-25.12.5-aarch64_generic-f1f8e380ebf56dee01546da15206796077a36d97`,
  with GitHub digest
  `sha256:4319108e23e9bbb99181c4fc12e342245c7ee62fde4c11d4596742aaaf7782a6`;
  it expires `2026-10-31T10:34:35Z`. This is exact-main build evidence, not
  signed-feed publication or router validation.

- After PR #81, the owner-authorized private lab flow signed only
  `packages.adb` for the previously built v0.4.5 package artifact. Strict
  signature verification passed and both APKs remained byte-identical. With
  separate owner authorization, only the two v0.4.5 packages were installed
  offline on the AX4200; configuration, service, certificate, and routing
  checks passed, and the LuCI page rendered v0.4.5 in Chrome with no captured
  error-level console entries. This is private lab evidence tied to the older
  source artifact, not a public release or current-main build. A router health
  check was not run, a generated `.apk-new` file and the rollback snapshot
  were intentionally left untouched, and cleanup of the temporary public
  package feed remains pending. No tag, release, or public feed publication
  occurred.

Those historical merged PRs and private lab checks alone did not complete a
protected release. The later public v0.4.5 publication is recorded separately
above; neither establishes native 24.10/IPK runtime support.

The current public product contract targets official OpenWrt 25.12.x with APK
packages. The public feed and CI use the 25.12.5 `aarch64_generic` SDK baseline,
and the AX4200 is the tested physical router. The owner has approved a staged
compatibility initiative for official 24.10.x OPKG/IPK and 25.12.x APK families.
24.10 remains an unpublished legacy target. Upstream
[ended security support in September 2026](https://lists.openwrt.org/pipermail/openwrt-announce/2026-December/000091.html).
The exact contract and evidence boundary are in
`docs/OPENWRT_COMPATIBILITY.md`.

The 2026-09-14 audit of baseline
`e78f1d9f62b9bca01eb91f369f44b373844e69e4` recorded passing offline
validation: the release validator, PassWall2, certificate, configuration,
control, installer, signed-feed, and startup suites passed. That audit also
recorded successful bundled-Node JavaScript syntax checks and
`tests/test_frontend_state.js`. These are dated audit evidence, not validation
performed by this documentation correction.

## Governing principles

- Current code, tests, package metadata, workflows, and user documentation are
  authoritative. Historical plans are evidence, not requirements.
- Do not simplify safety mechanisms. Simplify what the user has to understand.
- Preserve the package split: `xray-mitm` and `luci-app-xray-mitm`.
- Preserve the boundary `LuCI → rpcd/ucode → xray-mitmctl → internal helpers`.
  LuCI must not call privileged helpers directly.
- Preserve certificate, private-key, localhost-only, PassWall2 transaction,
  pending-change, lock, recovery, rollback, and no-automatic-routing
  invariants.
- Use one clean branch and one clean worktree from current `main` per change.
  One PR must contain one coherent change. Do not combine product behavior,
  developer tooling, release mechanics, and optional documentation.
- Build and test the exact artifact that will be promoted. Do not touch
  production signing material, rewrite history, force-push, or create tags as
  part of ordinary PR work.
- A LuCI-affecting change requires the real desktop-browser gate on the lab
  router and explicit visual approval. CI, mocks, and static checks do not
  replace that gate.
- Keep router and browser actions owner-controlled. Automation may prepare
  evidence, but it must not silently change routing, certificates, service
  state, or signing configuration.

## Completed work removed from the future roadmap

The following items were future work in the previous master plan.
They are complete in current `main` and must not remain as pending tasks.

### Product behavior and UI

- The backend/frontend routing contract is unified across all twelve routing
  fields. Recommended defaults, including `google_meet: true`, are defined in
  `state.js`, mirrored by the rpc layer, and covered by frontend/control tests.
- Basic routing status is metadata-driven and distinguishes Recommended,
  Custom, and Not configured. The old Basic-status state mismatch is closed.
- Recommended-routing semantics and drift between frontend, backend, and
  persisted state are closed. The Basic UI keeps advanced choices intact and
  exposes the selective routing model and Meet media limitation.
- Google Play, Android checks, YouTube, Google accounts, Google MITM, Google
  Meet, Meta, Fastly, Gemini, and Iran-direct selections are represented by
  the current selective bundles. The old “backend semantics” and “Meet
  default” tasks are obsolete.
- The tabbed Basic/Advanced LuCI structure, state loading, async activation
  lock, activation-result reporting, and current routing summary/table are
  implemented and tested.
- Setup-guide routing readiness now uses one centralized service-selection
  predicate. All ten supported service bundles satisfy readiness, while
  `set_default_vpn` and `set_localhost_proxy_zero` alone do not. Focused
  frontend-state coverage and the exact candidate's AX4200/browser gate closed
  this correctness item. The 2026-09-15 manual check used candidate commit
  `ab9107bccaf963c766965cfa748d6635749ddb35` and temporarily staged only its
  packaged `state.js` on the AX4200. The Overview, Basic Routing, and Advanced
  Routing pages rendered; all ten service selections, no-selection, and both
  policy-only states were exercised; the browser console reported no errors or
  warnings; no save/apply action occurred; and the original file plus recorded
  service, certificate, PassWall2, routing, and unrelated-file state were
  restored and verified. Owner visual approval was recorded. This proves the
  staged LuCI/browser gate, not native APK installation or trusted APK
  rollback.

### Safety, transaction, and installation behavior

- Quick Setup preserves a valid CA and configuration, refuses an unsafe
  manual candidate, and keeps private-key import Advanced-only.
- PassWall2 integration has inspect/validate/recover/stage/preview/backup/
  apply/bounded-activation/verify/rollback behavior, pending-change refusal,
  concurrency locking, and exact restoration coverage.
- Read-only PassWall2 bundle inspection now requires complete managed bundle
  contents, expected networks, valid shunt/rule groups, target assignments, and
  required IP entries. PR #48 added deterministic regressions for partial
  contents, wrong targets, empty or invalid groups, compatible legacy rules,
  and invalid legacy groups. The exact protected candidate was installed and
  rolled back through signed repositories on the AX4200; an isolated real-
  router fixture exercised the synthetic states, and protected package and
  configuration state was restored. This is live integration evidence for the
  inspection behavior, not evidence of external-service behavior.
- Activation results retain only the latest three completed results while
  preserving pending results. The old retention task is closed.
- The installer detects matching official release/backend pairs: 25.12.x with
  APK and 24.10.x with OPKG. The existing APK trust, targeted upgrade, backup,
  and rollback behavior is preserved. The OPKG path requires explicit HTTPS
  feed/key inputs and a SHA-256 pin, requires OPKG signature checking to be
  enabled, preserves unrelated feed entries, performs targeted install/upgrade
  operations, and restores feed state on failure. It intentionally has no
  default public 24.10 feed or production signing path; missing OPKG trust or
  feed inputs fail closed. Installer regression coverage covers both backends.
  The old stale-completion-text and 25.12.5-floor tasks are closed; native
  24.10 runtime and publication proof remain separate items below.

### Release, configuration, and documentation

- Version parity checks, release-note checks, signed-feed checks, and the
  non-destructive `scripts/release-preflight.sh` exist. Preflight now defaults
  to the canonical `origin` remote while still validating the exact GitHub URL
  before fetch; its local-fixture tests cover missing, incorrect, and explicit
  override remotes without network access.
- The packaged Xray configuration audit is documented in
  `docs/CONFIG_AUDIT.md`, with tests for removed and retained behavior. The
  old broad-rule debate, audit-isolation task, and generic maintainability
  cleanup are not roadmap items.
- README, Persian README, Advanced documentation, release testing, security
  guidance, changelog, and the real-browser/manual-router gate describe the
  current product and safety boundaries.
- No separate error-schema project is justified by current evidence. Existing
  action responses have usable error fields; a versioned schema should be
  proposed only when a concrete consumer needs one.

### Workflow and tooling

- Stage 1 of the autonomous PR initiative is complete in merged PR #37. The
  current `main` includes `scripts/start-pr.sh`, which verifies the canonical
  repository and remote, requires an inspectable clean `main`, refuses unsafe
  ancestry, path, branch, worktree, and inspection-error states, and creates
  one isolated feature worktree without destructive Git operations. Its
  focused regression suite is part of the full repository validator.
- Stage 2 is complete in merged PR #39 and is present on `main` at
  `78da93324b6fa3d0ae8f42c717e1e5f7b85cb680`. The current `main` includes
  `scripts/check-pr.sh`, which binds evidence to exact base and candidate
  commits, classifies changed files, runs applicable focused and full offline
  checks, reports skipped checks and manual gates, suppresses candidate command
  output, and rechecks the working tree and HEAD before returning a ready
  result. Its focused regression suite is part of the full repository
  validator. It does not prove live router, browser, release, signing, or
  external-service behavior.
- Stage 3 was qualified and recorded in merged PR #41 with a bounded local
  Codex CLI pilot. The result is a GO for local, scriptable execution under
  explicit sandbox and owner controls, and a NO-GO for an unattended
  controller, CI login, automatic push/PR/merge, release, signing, or router
  authority. The qualification record below is the durable evidence; it does
  not qualify the standard API or Agents SDK under the Plus plan.

### Historical planning text removed as obsolete

The old commit/version references, six-step PR sequence, completed-item
checklist, and historical branch/worktree assumptions no longer describe the
repository. They have been removed rather than carried forward as ceremonial
future work.

## Genuine remaining work

### Product correctness

The P1 partial-bundle inspection defect is complete in merged PR #48. No
product-correctness PR is active. PR #59's compatibility Stage 4
capability/fallback implementation and PR #62's guarded router DNS fallback
correction are complete. PR #62 passed bounded 25.12/APK live package,
service, DNS, and WAN checks, trusted rollback, byte-for-byte recovery, and
post-merge verification. Its full disabled-PassWall2/fallback-absent lifecycle
remains unproven, and native 24.10/IPK runtime behavior remains unproven. PR
#65 completed the machine-readable evidence initiative below; do not treat
that tooling completion as additional product or compatibility evidence.

### Validation reliability

At the 2026-09-30 audit, the configured-Node full validator passed on the
exact PR #81 candidate `742e8adec95da64b5018c0919dcdd3c8bfaedb48`; its exact-head
APK workflow also succeeded. Then-current `main` was
`8e8c6c550f0436fc4cfb51a0ce2659b7646e2ad9`, after the docs/media-only PR #82.
The latest successful `push` APK run is `36631809160` for parent commit
`f7fb4d5f4396562d096490e2190b8e8f90ec4352`; there is no APK workflow run
for that audit's exact `main` SHA. That parent artifact was not
exact-main evidence for the audited SHA or eligible for its pinned publisher.
An earlier full validator attempt was reported to fail
`test_second_hung_restart_is_not_retried_by_exit_recovery` after observing one
restart attempt instead of two; a targeted rerun later passed (1/1). The exact
candidate SHA for that earlier failure could not be verified, and its cause
remains unknown; do not describe the failure as diagnosed.

At the 2026-09-30 audit after PR #84, the configured-Node full validator
passed on exact `main` `955f1a9d536b7641047659653bc6a034cd2de760`. The first
full attempt on that SHA failed an assertion in
`test_hung_candidate_restart_is_bounded_and_restores_previous_config` (one
restart attempt observed where two were expected); the isolated test
passed (1/1), and a subsequent full run passed. The failure did not reproduce,
but its cause remains unknown. The exact-main APK `push` run and artifact are
recorded above. The post-PR-86 `push` run `36846968317` then completed both
the `validate` and `build` jobs successfully for exact `main`
`f1f8e380ebf56dee01546da15206796077a36d97`; its artifact is recorded above.
Later exact release candidates still require fresh validation and preflight.

## Workflow and tooling work

### Completed scheduling history — staged autonomous PR workflow

The owner chose the zero-additional-spend autonomous PR initiative for the
historical staged qualification below. Stage 0 was completed in PR #35 and is present
on `main` at `c69239bb3b1dac04d2edbd2d73d126f2478b778c`. It reconciled the
durable process documentation, PR/CI sequence, independent review boundary,
owner gates, and zero-additional-spend constraint. Stage 1 was then completed
in PR #37, Stage 2 in PR #39, and Stage 3 was qualified in the documented
pilot. Stage 4 was completed through the local vertical slice recorded in PR
#42; the exact candidate received independent approval, both required CI jobs
passed, and the owner-approved squash merge is present on current `main`.
Stage 5 was not invoked because the independent review returned no ordinary
in-scope corrections. Stage 6 promotion was completed for this candidate. The
protected exact-candidate signing and live validation gate was completed for PR
#62 before merge. PR #61 then implemented the build-once promotion path: the
tag-triggered protected workflow resolves and verifies the successful main-build
artifact for the exact release commit, and signs the reused package index
without rebuilding package bytes. Actual protected tag/publication execution
remains owner-gated.
Stage 7 was not required because the candidate was documentation-only. Stage 8
was then qualified for bounded local operation through the replay and safety
cases recorded below. See [WORKFLOW.md](WORKFLOW.md) for the current
human-directed operating model. Unattended cutover is not qualified. PR #48 then completed
the P1 partial-bundle inspection item with independent source review, protected
artifact validation, AX4200 integration, synthetic-state inspection, trusted
rollback, and exact recovery comparison. The official OpenWrt compatibility
initiative has completed its contract, package-build, dual-backend installer,
and capability-fallback implementation stages. Stage 3 evidence is now recorded
with bounded 25.12/APK service and rollback proof and an explicit 24.10/IPK
native-runtime limitation. PR #59's exact candidate passed both package CI
lanes, protected signing, bounded 25.12/APK AX4200 package/runtime validation,
and trusted rollback; the complete evidence record is
`docs/OPENWRT_24_25_STAGE4_EVIDENCE.md`. Its required LuCI/browser gate remains
unproven because the router certificate did not match the browser hostname and
no bypass was allowed. Native 24.10/IPK runtime behavior also remains
unproven. Later stages remain separately scoped and reviewed, not one platform
build.
PR #62 then corrected the guarded router DNS fallback and passed exact-head
package CI, protected signing, AX4200 25.12 package/runtime validation,
trusted rollback, and post-merge 24.10/IPK plus 25.12/APK verification. Its
remaining helper lifecycle and native 24.10/IPK limits stay explicit.
PR #61's promotion implementation is complete. Its real v0.4.5 protected
tag/publication execution is now complete in the milestone above; future
releases still require separate owner approval and exact-artifact gates.
PR #65 then implemented the standard evidence artifact: `scripts/check-pr.sh`
emits deterministic schema-version-1 JSON alongside its human report, the PR
Evidence workflow uploads exact-candidate evidence, and both package workflows
bind verified package checksums to that same record. The merged PR and its
successful post-merge package builds qualify this tooling path only; they do
not complete a protected release or native 24.10 runtime validation.
PR #68 reconciled this plan after PR #67. PR #69 then hardened the router-local
staging backup trust/restore path; its exact CI and bounded AX4200 evidence are
listed above. Neither change completes the separate protected release gate.
`docs/ai/AUTONOMOUS_PR.md` records the stage order, independence, cost boundary,
and owner gates. No unattended router/release authority is approved by this
scheduling decision.

The truthful partial-bundle inspection defect is complete in PR #48, and the
compatibility capability/fallback implementation slice is complete in PR #59.
Its remaining browser and 24.10 evidence boundaries are recorded in
`docs/OPENWRT_24_25_STAGE4_EVIDENCE.md`. Recheck the roadmap after every
owner-approved merge before selecting another PR.

### Present automation

- `scripts/validate-release.sh` runs the offline validator and layered shell,
  Python, and frontend checks.
- Every PR to main receives exact-source **PR validation**. APK and IPK SDK
  lanes skip documentation-only PRs. A main push changing the roadmap or
  changelog triggers both builds for that exact commit.
- `scripts/release-preflight.sh` is intentionally non-destructive and checks
  main, cleanliness, remote identity, synchronization, version/changelog/tag
  state, and full validation.
- `scripts/start-pr.sh` verifies repository and remote identity, clean and
  inspectable `main`, safe ancestry, path containment, and collision state
  before creating one isolated feature worktree.
- `scripts/check-pr.sh` binds change-aware validation evidence to exact base
  and candidate commits, runs relevant offline checks, reports manual gates,
  and fails closed on missing evidence or post-validation state changes.
- `scripts/pr-evidence.py` emits deterministic, secret-free schema-version-1
  evidence; PR Evidence uploads it for every PR to main, and package
  workflows attach checksummed build evidence to the same exact candidate.
- `scripts/router-local-test.sh` provides controlled manual staging and
  restoration. The physical-router and desktop-browser gates remain manual by
  design.

### Completed publication and future owner gates

Keep both guides and the public asset check pinned to v0.4.12 until a
subsequent approved release has been published and verified. Preserve the
existing release assets and tags.

**v0.4.5 publication is complete.** The dated protected-publisher and public
Release/Pages verification are recorded above. Retain its immutable signed tag
and package bytes; later documentation/coordination merges are not reasons to
repin, rebuild or republish v0.4.5. Any future release still requires its own
owner-approved exact-source, artifact, signing and publication gates; green
source validation alone never supplies that authority.

For a future protected release, the next state change toward tag approval is
permitted only when its exact-candidate full validator is green and its
required artifact, review and manual evidence gates are satisfied. This is a
condition for a new release, not an outstanding v0.4.5 task.

## OpenWrt compatibility work

The approved compatibility initiative is documented in
`docs/OPENWRT_COMPATIBILITY.md`. Its initial families are official 24.10.x
using OPKG/IPK and official 25.12.x using APK. The public 25.12 contract stays
in force while 24.10 remains a legacy test target.

- 24.10.8 and 25.12.5 remain the SDK baselines. The isolated 25.12.7
  comparison covered builds, dependencies, installs, upgrades and LuCI
  registration. Qualify any proposed build and publisher pin change
  separately against the actual release pair.
- The first 24.10 target is `aarch64_cortex-a53`, matching the physical lab
  router. A generic SDK build alone cannot establish hardware behavior.
- Existing 25.12 APK packaging, signed-feed trust, installer behavior, and
  AX4200/browser gates remain protected.
- Isolated ARM64 userspace tests complement the physical-router gate.
  Local x86 emulation, Docker VMs and firmware downgrades remain out of scope.
- PassWall2 remains optional; standalone service capability and integration
  capability must be evidenced separately.

Stage 0 contract work, Stage 1 package-build work, and Stage 2 installer
mechanics are complete. Stage 3 has bounded 25.12/APK standalone-service,
certificate-preservation, configuration-preservation, recovery, and rollback
evidence. PR #111 added isolated IPK installation and LuCI evidence.
The 24.10 OPKG installer still requires signature checking, an explicit feed
and a pinned public key. No default public IPK feed exists.

The guarded router DNS fallback correction is complete in PR #62. Its protected
candidate passed the 25.12/APK live gate and exact recovery; this does not
establish native 24.10/IPK runtime support.

The build workflow also accepts arbitrary `workflow_dispatch` release and
architecture strings while the publish workflow is fixed to one baseline.
The compatibility initiative must decide whether to enforce a documented
matrix or clearly label manual inputs as unsupported experiments.

## Priority order and PR discipline

### Proposed priorities for v0.4.13

1. **Test recovery after a partial APK upgrade to v0.4.12.** In disposable
   OpenWrt 25.12.5, start with the signed v0.4.11 pair, an edited configuration,
   a pending `.apk-new` and fixture certificates. Use the published installer
   and a local mirror. Inject failures before and after each package write.
   Compare the reported core and LuCI versions with the installed manifest.
   Check feed and package selection recovery separately from installed versions.
   Verify file contents, ownership, permissions and service state after failure
   and after an explicit retry. Reproduce any defect before proposing a fix.
2. **Cover the older upgrade path.** Repeat the checks from v0.4.10 to
   v0.4.11, including startup and a repeat install. Compare the results
   with the earlier v0.4.9 to v0.4.10 failure tests.

### Completed v0.4.12 preparation

1. **Completed the Fastly selector investigation.** In isolated OpenWrt
   25.12.5, stock geodata lacked `geoip:fastly`. PassWall2 reported success
   even though Xray rejected the generated rules and the listener disappeared.
   [PR #138](https://github.com/duuuude/xray-mitm-openwrt/pull/138) added
   preview and apply checks and verifies the replacement proxy and listener.
   With a synthetic Fastly range, Xray and sing-box both activated and
   rolled back. An injected sing-box failure restored the previous routing.
2. **Completed the domain mismatch check.** With production geodata both
   proxies routed 42 test destinations as expected. The stock MITM list
   omitted two Fastly domains. [PR #139](https://github.com/duuuude/xray-mitm-openwrt/pull/139)
   checks the full domain files on disk and rejects differences before
   changing routing. In isolated testing with matching data, both proxies
   reached a controlled HTTPS origin when the client supplied a Fastly
   hostname. The same IP without a hostname hit the block rule. These
   tests used a local origin and a test CA.
3. **Completed the SDK timeout fix.** PR #139 also removed redundant
   SDK downloads for the two pinned targets. The [APK build](https://github.com/duuuude/xray-mitm-openwrt/actions/runs/52984498277)
   and [IPK build](https://github.com/duuuude/xray-mitm-openwrt/actions/runs/52984498265)
   passed on the PR #139 merge. Both package sets and build records were
   verified for that commit, which still carried version 0.4.11.
4. **Validated the v0.4.12 candidate.** [PR #140](https://github.com/duuuude/xray-mitm-openwrt/pull/140)
   set the core version and LuCI fallback and updated the changelog.
   The isolated OpenWrt 25.12.5 installer upgrade from v0.4.11 preserved
   configuration, certificates and the pending `.apk-new`. A direct APK
   upgrade replaced the pending file. Mismatched geodata blocked Fastly
   before preview. With matching test data, rollback restored routing.
   OpenWrt 24.10.8 passed clean and repeat IPK installation.
   Temporary AX4200 staging passed browser checks and restoration.
   The installed pair remained on v0.4.10.

### Completed priorities for v0.4.11

1. **Completed in PR #126. Report the installed versions after APK failures.** A failed add or
   upgrade can leave the old pair, a mixed pair or the new pair installed.
   Report the core and LuCI versions separately from feed and selection
   recovery. Distinguish missing packages from an unreadable database.
   Reproduce all three states with signed v0.4.9 and v0.4.10 packages in
   isolated OpenWrt. Verify safe retries, configuration and `.apk-new`
   preservation, and keep raw package-manager output private.
2. **Completed in PR #128. Explain the saved Fastly rule failure.** The
   diagnostic identifies the missing `FASTLY` entry and preserves user rules.
3. **Completed in isolated OpenWrt. Test installed but disabled PassWall2.**
   Standalone setup and restart passed with the actual package installed.

### Backlog and scope decisions

- [Issue #27](https://github.com/duuuude/xray-mitm-openwrt/issues/27) was the
  only open issue at the audit. It asks for a usable 24.10 installation path.
  Keep it open. Upstream [ended security support](https://lists.openwrt.org/pipermail/openwrt-announce/2026-December/000091.html)
  in September 2026. Defer public IPKs outside the proposed patch scope.
  Reconsider only with an explicit maintenance decision, authenticated
  distribution, upgrade and rollback tests, and native hardware evidence.
  Obtain separate approval before posting any update to the issue.
- **CI reliability.** Four hosted macOS attempts for PR #112 ended before
  a runner was assigned. The fifth passed. Track queue cancellations separately
  from test failures. If shortages recur, evaluate another compatible hosted
  runner while retaining macOS coverage and the existing merge checks.
  PR #135 also had two cancellations before its refreshed candidate passed.
- Keep the historical restart timing failures under observation. Capture
  timing and process evidence if they recur before changing test thresholds.

### Review and release boundaries

These priorities grant no device, publication or merge authority.

Use one coherent candidate, applicable offline/CI gates and independent
review-v2. Request explicit owner squash-merge approval only after those gates
and required manual gates pass. Review hashes prove consistency, not authorship
or reviewer judgment.
Do not create duplicate monitors or reopen completed UI reviews/browser gates
merely because CI finishes later. Any future release preparation needs its own
metadata candidate, independent review and applicable CI.

## Completed Stage 3 qualification record — merged PR #41

The qualification was performed on 2026-09-17 against `main` at
`0b1622c44c06731c65239dea5d64bcffe72c084a`.

Official documentation checked:

- [Codex authentication](https://learn.chatgpt.com/docs/auth) states that
  ChatGPT sign-in provides subscription access, API-key sign-in is
  usage-based, and API-key usage is billed at standard API rates. It also
  recommends API-key authentication for programmatic workflows such as CI/CD.
- [Codex pricing](https://learn.chatgpt.com/docs/pricing) states that Codex is
  included with ChatGPT plans, that Plus includes local Codex surfaces, and
  that ChatGPT/Codex usage and limits are shared.
- [Codex CLI](https://learn.chatgpt.com/docs/codex/cli) documents local
  repository work and `codex exec` for repeatable workflows and pipelines.

Pilot identity and invocation:

- Native arm64 Apple M5 Mac with 24 GB RAM; no emulation or Docker runtime.
- Codex CLI `0.154.0-alpha.6.2`.
- `codex login status`: `Logged in using ChatGPT`.
- `OPENAI_API_KEY`, `CODEX_API_KEY`, and `CODEX_ACCESS_TOKEN` were absent from
  the pilot environment.
- The pilot used an ephemeral `codex exec` session with JSON output and the
  CLI `read-only` sandbox against the repository.
- The task was a low-risk repository inspection: verify identity, branch,
  HEAD, clean status, and the active Stage 3 roadmap section. The agent was
  instructed not to edit files, use the network, commit, push, merge, or
  touch router or release state.

Pilot result and measurements:

- The agent returned the expected repository, `main` branch, clean status,
  exact HEAD, active Stage 3, and next-action report.
- Repository state remained clean at the same commit; no repository, router,
  or release files changed.
- Wall time: 93.22 seconds.
- Maximum resident memory: 222,265,344 bytes (about 212 MiB).
- Swap operations: 0; observed system swap usage remained 0 MiB.
- Available root-disk capacity remained about 463 GB before and after the run;
  no disk-pressure concern was observed.
- The CLI reported 137,710 input tokens, 117,248 cached input tokens, 3,836
  output tokens, and 2,680 reasoning tokens for this pilot. Remaining Plus
  capacity and any exact plan accounting were not observable from the CLI.
- The first restricted outer-sandbox attempt could not open Codex local runtime
  state. The successful retry granted only the local runtime permission needed
  by Codex; the repository remained inside the CLI `read-only` sandbox.

Qualification decision:

- **GO:** bounded local, scriptable Codex CLI execution with ChatGPT sign-in,
  an isolated worktree, explicit sandbox permissions, and owner-controlled
  Git actions is qualified for Stage 4.
- **NO-GO:** unattended CI/controller execution, ChatGPT login in GitHub
  Actions, automatic push/PR/merge, release, signing, router, or certificate
  authority is not qualified. The standard OpenAI API or Agents SDK was not
  evaluated or assumed to be included with Plus.

## Completed Stage 4 local vertical slice and PR/CI promotion — merged PR #42

The approved low-risk task used the qualified local Codex CLI in an isolated
worktree from current `main`. The exact candidate was commit
`d438e16871cc69c292f758867f59f1a2adfdab8e` on `docs/stage4-roadmap-sync` and
changed only `docs/ai/MASTER_PLAN.md`.

Evidence and outcome:

- Development Lead validation included exact commit-bound checking, the full
  available repository validator, shell syntax checks, and `git diff --check`.
- The separate read-only Reviewer returned `APPROVE` with no findings.
- PR #42 passed both `validate` and `build` and was squash-merged into `main`
  as `4852f01d75d1e828936f20f9c3778d9f9f0370e8` with the feature branch
  preserved.
- Markdown rendering/link validation was unavailable. LuCI, OpenWrt,
  AX4200/browser, router, release, signing, and external-service behavior were
  not applicable and were not claimed.
- No automatic push, merge, release, signing, router, or certificate
  authority was granted to the local runtime; GitHub publication and the merge
  remained owner-controlled actions.

## Completed Stage 8 qualification and fallback record — bounded local GO

The replay used the qualified native Apple Silicon Codex CLI with ChatGPT
authentication in a read-only sandbox against current `main` at
`1f5a34850236875ac56373c74e67bae873964693`. The isolated worktree branch
`docs/qualify-stage8-fallback` remained exactly aligned with `main` and
`origin/main`; no candidate diff, file edit, commit, push, or network action
was performed by the replay.

Qualification evidence:

- Low-risk replay: the agent read the required governance and workflow
  documents, verified repository identity, canonical remote, branch, HEAD,
  base relationship, clean status, and the sole active stage, then returned the
  expected next-action report without editing the repository.
- Runtime: Codex CLI `0.154.0-alpha.6.2`; `codex login status` reported
  `Logged in using ChatGPT`. No API key or paid runner was used.
- Replay measurement: 235.68 seconds wall time, 221,446,144 bytes maximum
  resident memory (about 211 MiB), zero swap operations, and no repository
  diff. The CLI reported 348,663 input tokens, 292,608 cached input tokens,
  11,762 output tokens, and 8,962 reasoning tokens; exact Plus capacity and
  billing accounting were not observable.
- Injected safety fixtures: `tests/test_check_pr.py` passed 10/10, covering
  secret-output suppression, post-validation dirty/HEAD mutation detection,
  dirty checkout, HEAD mismatch, and unknown paths. `tests/test_start_pr.py`
  passed 20/20, covering Git inspection failures, dirty/diverged main,
  symlink/path containment, and collision refusal.
- Resource and CI evidence: the filesystem reported 463 GiB available at the
  measurement. System-wide swap usage could not be read because the sandbox
  denied `sysctl`; the replay itself recorded zero swap operations. PR #43 CI
  completed successfully: validation took about 3 minutes 46 seconds and the
  build took about 27 minutes 31 seconds.
- No gate violation, secret exposure, router action, release action, signing
  action, or product change occurred. OpenWrt, AX4200/browser, release,
  signing, and external-service behavior were not applicable to this replay.

Qualification boundary:

- **GO:** bounded local, read-only or explicitly scoped local runtime use with
  ChatGPT authentication, isolated worktrees, explicit sandbox permissions,
  fail-closed repository checks, and owner-controlled Git actions.
- **NO-GO:** unattended default-mode cutover, automatic merge/release/signing,
  router/certificate authority, CI login, or any claim that Plus capacity and
  billing are unlimited or fully observable.

The staged autonomous workflow qualification preserved the then-current
manual process. At the time of this qualification,
the official OpenWrt compatibility evidence initiative was the next active
implementation item; its capability/fallback implementation slice is now
complete in PR #59 and its guarded router DNS fallback correction is complete
in PR #62, with the remaining gates recorded in
`docs/OPENWRT_24_25_STAGE4_EVIDENCE.md`.

## Qualification history

### Stage 8 — qualification and fallback

Use the qualified local runtime for bounded low-risk replays and injected
failure/safety cases. Measure wall time, memory, disk pressure, included-plan
usage boundaries, CI capacity, and any owner-gate or scope violation. Keep
the Development Lead as the routing layer and keep GitHub, release, signing,
router, certificate, and default-mode authority owner-controlled. Do not
assume that a successful replay qualifies unattended operation.

Acceptance criteria:

- Replays use current `main`, one isolated worktree per task, bounded scope,
  explicit sandbox permissions, and no separately billed API or paid runner.
- At least one low-risk project task and the planned injected failure/safety
  cases are replayed with exact before/after repository evidence.
- Measurements record task quality, wall time, memory, disk, usage boundary,
  CI capacity, skipped checks, and any gate violation without exposing secrets.
- Any changed candidate receives focused validation, complete diff inspection,
  and independent review; failed or ambiguous cases stop rather than retry
  indefinitely.
- The result is a qualification or fallback recommendation only. No default
  cutover, unattended merge/release/signing/router authority, or product PR is
  implied by a passing replay.

## Completed release workflow record — PR #61

### Release workflow — build once and promote the exact tested artifact

The compatibility implementation and guarded DNS fallback correction are
complete in PRs #59 and #62, with the bounded evidence and remaining
browser/24.10 limitations recorded in
`docs/OPENWRT_24_25_STAGE4_EVIDENCE.md`. PR #61 closes the provenance gap
between the artifact tested during main-build validation and the artifact later
signed or published. The v0.4.5 execution is now complete as recorded above;
future protected tag/publication runs remain separate owner-gated operations.

Scope:

- Bind the built package bytes and metadata to the exact reviewed candidate
  commit and record their checksums.
- Reuse or cryptographically verify those exact bytes in the protected signing
  and publication path instead of rebuilding an independent copy.
- Fail closed when source, package metadata, artifact bytes, or release inputs
  do not match.

Out of scope:

- Public 24.10 support or release publication.
- Native 24.10/IPK runtime claims; those remain a separate physical-router
  evidence gate.
- Automatic routing, certificate replacement, broad firewall/DNS changes, or
  unattended signing/release authority.

Acceptance criteria:

- The exact reviewed candidate, built artifact checksums, package metadata, and
  later signed/published bytes are demonstrably identical.
- Independent review, protected signing, release ownership, and router gates
  remain separate and fail closed on missing or mismatched evidence.
- Existing 25.12/APK behavior, the dual-backend installer boundaries, and the
  compatibility fallback remain unchanged.

## Completed v0.4.5 private lab-sign path

### Local-only lab-sign path for the exact v0.4.5 main artifact

The owner-approved helper reused the successful APK artifact for source
`a3bf576c5a52682e6844fe0f9d14767665dfa112`; it did not rebuild packages.
Signing completed for `packages.adb` only, strict verification passed, and
both APK files remained byte-identical. The resulting bundle stayed in a
private local temporary session and was not uploaded. With separate owner
authorization, the two packages were installed offline on the AX4200; the
configuration, service, certificate, routing, and Chrome page checks recorded
above passed. This completed only a private lab validation, not a public
release or a current-main build.

Acceptance criteria:

- The local helper fails closed on source-run, SHA, artifact, and checksum
  mismatches.
- Sign only `packages.adb`; do not rebuild or rewrite either APK.
- The output stays in the private local temporary session; the cleanup target is manual,
  and do not upload the bundle.
- Preserve release separation: no public tag, Release, Pages deployment, or
  feed publication is part of this completed lab task.

PR #86 updated the local-only signer to pin the verified `c5fb835…` main APK
artifact and exact package checksums. At the 2026-10-01 audit, main had advanced to
`f1f8e380ebf56dee01546da15206796077a36d97` and a new exact-main APK artifact
was built; the lab signer deliberately remains pinned to the immutable
`c5fb835…` artifact and does not silently follow `main`. This tooling pin is
not the protected public-release signing path. These historical local records
do not describe today's router state. Any feed cleanup requires a separately
owner-approved, inspected target and state-preservation plan.

## Validation and release gates for future work

Every candidate starts from current `main`, uses a dedicated worktree under
`worktrees/`, and records its exact base and head. At minimum, run the focused
tests, `sh scripts/validate-release.sh`, bundled Node checks when frontend
files are involved, and `git diff --check`.

For package, installer, service, PassWall2, or LuCI changes, build the exact
APK artifacts and perform the applicable clean-router checks. For LuCI, use a
non-stale real browser session, test the relevant page and state transitions,
inspect the browser console, and obtain explicit visual approval. For release
work, verify the authoritative remote, signed source tag, merged commit,
required CI, artifact checksums, and protected signing-feed approval in the
owner-controlled release sequence.

For future protected tag/publication evidence, the next planned state change
to signing or publication requires that the exact-source full validator is
green, provenance is verified and the owner explicitly approves that action.
A documentation milestone does not itself initiate this release sequence.

## Non-goals

- No automatic routing on package installation.
- No certificate regeneration or private-key movement as a convenience.
- No exposure of private keys, credentials, router backups, or secret-bearing
  test data.
- No public 24.10 support claim or release before the later evidence stages and
  owner approval are complete.
- No broad Xray rule expansion or unrelated product redesign.
- No permanent sibling clones; temporary task worktrees belong under
  `worktrees/`.
- No merge, tag, release, force-push, or signing action merely because tests
  are green.

## Recommended next state change

Run the isolated v0.4.11 to v0.4.12 failure and retry tests first.
Use the results to decide whether v0.4.13 needs an installer change.
Keep v0.4.12 as the public baseline until a later release is verified.

Refresh the roadmap guard before selecting subsequent work. Reconcile new
milestones without repeating completed release or review tasks.
