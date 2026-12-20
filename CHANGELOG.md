# Changelog

## 0.1.0 — 2026-12-21

First public release of **Tectonic Reworked**, a Tectonic 3.0.32 worldgen port for Horizon
26.3 (`c666da0`, native API 0.2), packaged for GitHub install, native-build and registry
submission.

- Rebuilt against the official Horizon `c666da0` SDK instead of local checkouts: the mod now
  compiles with the signed exact-build SDK used by the Horizon launcher.
- New mod id `tectonic_reworked` (the registry id `tectonic` is owned by another project);
  Tectonic upstream stays credited and the data version (3.0.32) is unchanged.
- Committed the converted Tectonic base pack and Terratonic overlay under
  `assets/tectonic_reworked/datapacks/` (MIT) so GitHub source archives and release `.hmod` packages are
  self-contained; added `tools/verify_packs.py`.
- Added native unit tests for Tectonic config resolution and `TECTONIC_<KEY>` overrides; added
  official-style CI (format, clippy, tests, pack verification, official build and package
  check).
- Added licence/notice files for Tectonic, registry page/entry kit, icon, README and docs.
- Runtime fixes found while testing in the official launcher: bundled packs now live under the mod's own
  `assets/tectonic_reworked/datapacks/` namespace (the pack finder matches a location's namespace to the
  package id), and `tectonic:config_constant` is registered as a qualified id in the `tectonic` namespace
  (`namespaces = ["tectonic"]`) so the data packs resolve the native density type.
- Removed copied Minecraft data from the package after review: the Tectonic
  noise-settings override (vanilla spawn_target/noise_router/material_rule
  tables), five material-rule files identical to vanilla, the aquifer
  functions only that override referenced, and two unread tags are no longer
  bundled. Horizon's own noise settings reference the same density-function
  ids, so Tectonic's density overrides still drive terrain; its custom aquifer
  functions and debug labels are dropped (vanilla aquifers apply).
- Verified in the official Horizon launcher 0.2.111 (nightly `c666da0`): installed from the GitHub release,
  native-built with no mods left out, headless seed-42 world loaded and generated chunks; spawn
  `[-47.5, 90.0, 400.5]` vs `[-31.5, 71.0, 0.5]` for a no-Tectonic control build of the same seed.
- Terralith is no longer bundled or released: its Stardust Labs License forbids redistributing
  modified versions. Local Terralith conversion tooling remains in the private
  `Awin-G/horizon-terralith` repository and in the workspace archive for personal use; the Terratonic overlay is still
  enabled when a local `terralith` mod is present.
- Removed the local Horizon API patch requirement from the public mod (that patch only served
  the local Terralith native features `disk` / `simple_block` / `bamboo`, which are not part of
  this release).
