**Project:** `tectonic_reworked` (new native mod)

**File:** https://github.com/Awin-G/horizon-tectonic-reworked/releases/download/v0.1.0/tectonic_reworked-0.1.0.hmod

New project entry `mods/tectonic_reworked.toml`, icon `icons/tectonic_reworked.png`, and one in-game
screenshot `screenshots/tectonic_reworked/01-seed42.png` (Tectonic Reworked alone in a seed-42 world).

- [x] I made it, or I am allowed to publish it, under the licence the entry names.
- [x] If it ports or translates another mod, the original's licence allows it (or its authors agreed), and my page credits and links the original.
- [x] It has no code, assets or data from Minecraft, Mojang or Microsoft, and nothing that harms players.
- [x] I read and accept the [mod policy](https://github.com/horizon-rust/horizon-mods/blob/main/MOD-POLICY.md): I am this project's author or publisher and responsible for it; the Horizon project is not.
- [x] The `source` link has the code this file was built from.
- [x] I ran `cargo horizon-mod check <file>` and it passed.

### Details

- Release asset: `tectonic_reworked-0.1.0.hmod`, 106,690 bytes, SHA-256
  `3cbde6fd3fb68a5a5079f3fa59b030998d28969c75a29533b1722db11603cd6e` (rebuilt after the review comment below).
- In response to the inline review about copied game data: Tectonic's
  `noise_settings/overworld.json` (which repeats vanilla's `spawn_target`, `noise_router`, `material_rule` and
  debug tables), the five material-rule files identical to vanilla, the aquifer functions only that override
  references, and two unread tag files are now omitted from the package. Horizon's own noise settings
  reference the same density-function ids, so Tectonic's density overrides still drive terrain; Tectonic's
  custom aquifer functions and debug labels are dropped (vanilla aquifers apply). `tools/verify_packs.py`
  now rejects those paths, and `NOTICE.md`/`README.md` document the trade-off. The package contains only
  Tectonic-authored/adapted data and the Terratonic overlay.
- Built and checked with `cargo-horizon-mod` from Horizon `c666da0`:
  format `native-1/c666da0ce8ba97d5542e9d321d40f9df10455e29/e59da9094f0c2fdda6c627fe9eff22dec6a906f0`,
  portable; `cargo horizon-mod check target/horizon-mod/tectonic_reworked.hmod` passes without licence warnings.
- The mod has no mixins/modules; it pins the list-backed `e59da909` mixins revision because the current
  releases list does not yet pin `4b21053b`, which the launcher refuses for native builds.
- Source: https://github.com/Awin-G/horizon-tectonic-reworked (MIT; `LICENSE`, `LICENSE-TECTONIC`, `NOTICE.md`).
  Original Tectonic by Apollo and contributors, MIT; Terralith is not included or redistributed (Stardust
  Labs License); the Terratonic overlay only names Terralith ids to coexist with a locally installed Terralith.
- Local checks: `python3 tools/verify_packs.py`, `cargo fmt -- --check`,
  `cargo clippy --all-targets -- -D warnings`, `cargo test` (6 passed), `cargo horizon-mod build`
  and `cargo horizon-mod check <hmod>` all pass.
- Installed through the official Horizon launcher 0.2.111 (nightly `c666da0`) and native-built there
  (`left_out: []`). Headless seed-42 worlds: Tectonic spawns at `[-47.5, 90.0, 400.5]`; a control native
  build without Tectonic spawns at `[-31.5, 71.0, 0.5]`. No worldgen errors or data-pack warnings.
