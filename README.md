# Tectonic Reworked

A worldgen port of **Tectonic 3.0.32** for [Horizon](https://github.com/horizon-rust/horizon) 26.3
(the Rust rewrite of Minecraft Java Edition), packaged as a native mod that can be installed
from GitHub in the Horizon launcher or submitted to the mod registry.

<p align="center"><img src="icon.png" width="128" alt="Tectonic Reworked icon"></p>

| | |
|---|---|
| Mod id | `tectonic_reworked` |
| Version | `0.1.0` (Tectonic 3.0.32 data) |
| Horizon | 26.3, native API 0.2, pinned `c666da0` / Mixins `e59da909` |
| Side | both (server-side worldgen data + native pack/config hooks) |
| Licence | MIT (project code and converted Tectonic data; see `LICENSE`, `LICENSE-TECTONIC`) |
| Source | <https://github.com/Awin-G/horizon-tectonic-reworked> |

> 中文简介：把 **Tectonic 3.0.32** 的地形世界生成移植到 Horizon 26.3 的原生模组，
> 以两个内置数据包提供大陆、深海、山脉、洞穴、地下河等 Overworld 地形；带原生
> `tectonic:config_constant` 密度函数节点与 `TECTONIC_<KEY>` 环境变量覆盖。
> **Terralith 不再随仓库分发**（Stardust Labs License 禁止再分发修改版）；本地
> Terralith 工具链保留在私有仓库 `Awin-G/horizon-terralith` 与工作区归档中，仅个人使用。
> 详细中文文档见 [`docs/tectonic.md`](docs/tectonic.md)。

## What it does

Tectonic's terrain is vanilla density functions, noise router entries, noise settings and
material rules, so the mod carries its worldgen as data packs and registers them through a
small native entry point:

- **Base pack** — `assets/tectonic_reworked/datapacks/tectonic`: Tectonic's density functions,
  noises, splines and terrain shaping, always active and registered at `PackPosition::Top` so its
  Overworld files win over shared `minecraft:` files. Works on its own.
- **Terratonic overlay** — `assets/tectonic_reworked/datapacks/terratonic`: only registered while a
  mod with id `terralith` is enabled, so Tectonic coexists with a locally installed
  Terralith. No Terralith data is bundled.
- **Native config node** — `tectonic:config_constant` is a native `DensityFunctionType`.
  The 21 config nodes keep their JSON form and resolve at worldgen-data load time from
  Tectonic 3.0.32 defaults; override a key at launch with `TECTONIC_<KEY>` (for example
  `TECTONIC_VERTICAL_SCALE=1.5 TECTONIC_OCEAN_OFFSET=-1.0`). `min_y`/`max_y` stay fixed
  because the build-time `config_clamp` bounds use them.

## Install

### Horizon launcher, from GitHub

In the Horizon launcher: **Mods → Add from GitHub**, then enter:

```text
https://github.com/Awin-G/horizon-tectonic-reworked
```

The launcher resolves the latest release `.hmod` (or the default branch source archive),
downloads it, checks it, and compiles the native mod against its exact signed SDK. Approve
native code when asked. This is the same flow as any native mod installed from GitHub; it is
not a registry review.

To use a specific release: `https://github.com/Awin-G/horizon-tectonic-reworked/releases/tag/v0.1.0`.

### From a checkout

```sh
cargo install --locked --git https://github.com/horizon-rust/horizon \
  --rev c666da0ce8ba97d5542e9d321d40f9df10455e29 cargo-horizon-mod
cargo horizon-mod build                 # fetches the pinned SDK, builds target/horizon-mod/tectonic_reworked.hmod
cargo horizon-mod check target/horizon-mod/tectonic_reworked.hmod
horizon-launcher native-build . --instance "My Instance" --trust-native-code
```

### Registry (horizon-mods)

The submission kit lives under [`registry/`](registry/): a ready-to-copy page file
(`horizon-registry.toml`), a registry entry with fields, icon and release link, and exact
PR steps. The registry is reviewed separately from GitHub installs; see
[`docs/registry.md`](docs/registry.md).

## Compatibility and known limits

- Built for Horizon's Minecraft 26.3 native API 0.2, pinned to Horizon
  `c666da0ce8ba97d5542e9d321d40f9df10455e29` and Horizon Mixins
  `e59da9094f0c2fdda6c627fe9eff22dec6a906f0`. Native mods are rebuilt when the Horizon
  build changes; `cargo horizon-mod update` moves the pin.
- Horizon's data-pack loader has no Lithostitched placement conditions, so three decorative
  underground-river placed features (lanterns, lichen, ice) are omitted; underground-river
  terrain carving and density shaping remain. `lithostitched:slope` material conditions are
  approximated with `minecraft:steep`.
- There is no in-game config screen. Tectonic's default config is expanded at conversion
  time; `tectonic:config_constant` can be overridden with `TECTONIC_<KEY>` environment
  variables.
- **No copied vanilla (Mojang) data is shipped.** Tectonic's own `noise_settings/overworld.json`
  repeats vanilla's `spawn_target`, `noise`, `noise_router`, `material_rule` and debug tables, so
  it is left out; Horizon's own noise settings reference the same density-function ids, so the
  Tectonic terrain overrides still drive generation. For the same reason the five material-rule
  files Tectonic copies verbatim from vanilla, the aquifer density functions only that dropped
  settings file references, and two unread tag files are omitted. As a result Tectonic's custom
  aquifer functions and debug labels are not applied (vanilla aquifers are used); terrain, caves,
  underground rivers, biome parameters and surface shape are.
- Terralith's extra terrain in the Terratonic overlay (`tectonic:base_terrain`, e.g.
  `alpha_islands` bodies) is not applied because Tectonic 3.0.32's `final_density` no longer
  references it; this follows upstream data and was not changed.
- Tectonic 3.1.0+beta3 declares `breaks: terralith: *`; this port follows the latest stable
  3.0.32 data.
- Design and conversion evidence is in [`docs/tectonic.md`](docs/tectonic.md); the
  [`screenshots/`](screenshots/) image is Tectonic Reworked alone. The earlier Terralith+Tectonic
  local harness notes and screenshots live in the private `Awin-G/horizon-terralith` repository.

## Verification (0.1.0)

- `cargo horizon-mod build` and `cargo horizon-mod check target/horizon-mod/tectonic_reworked.hmod` with the
  official checker at Horizon `c666da0` pass:
  `native-1/c666da0ce8ba97d5542e9d321d40f9df10455e29/e59da9094f0c2fdda6c627fe9eff22dec6a906f0`,
  portable, and free of licence warnings. The release asset's size and SHA-256 are on the release page and in
  the registry entry; the package is rebuilt whenever a packaged file changes.
- `python3 tools/verify_packs.py`, `cargo fmt -- --check`, `cargo clippy --all-targets -- -D warnings` and
  `cargo test` (6 passed) pass.
- **Official launcher 0.2.111, nightly `c666da0`**: Add from GitHub resolved the release asset, the launcher
  validated it and native-built it (`native-c666da0-...`, `left_out: []`). A headless launch of a new seed-42
  world (`--world ... --seed 42 --offscreen --control`) reached the playing state and generated chunks with
  no worldgen errors and no data-pack warnings; spawn was `[-47.5, 90.0, 400.5]`.
- **Control**: the same seed-42 world generated by a native build with Tectonic Reworked left out spawns at
  `[-31.5, 71.0, 0.5]` with visibly different terrain, so the Tectonic packs are active.
  (Native mods are baked into a native build; toggling `horizon-mods.txt` does not unload one, so the control
  was built without it.)
- `screenshots/01-tectonic-reworked-seed42.png` is Tectonic Reworked alone in that official-launcher seed-42 world.

## Repository layout

| Path | Contents |
|---|---|
| `horizon-mod.toml` | Mod identity, API, capabilities, pinned Horizon/Mixins revisions |
| `Cargo.toml`, `src/lib.rs` | Native module: pack registration + `tectonic:config_constant` (with unit tests) |
| `assets/tectonic_reworked/datapacks/` | Committed Tectonic base pack and Terratonic overlay (converted data, MIT) |
| `tools/prepare_pack.py` | Regenerates the packs from the pinned upstream Tectonic jar |
| `tools/fetch-upstream.sh` | Downloads and verifies the pinned Tectonic jar |
| `tools/verify_packs.py` | Offline checks for the committed packs (CI) |
| `registry/` | Registry page/entry drafts, icon, and submission instructions |
| `.github/workflows/ci.yml` | Format, clippy, unit tests, pack checks, official build and package check |
| `docs/` | Detailed design, conversion rules, verification and registry submission notes |
| `screenshots/` | `01-tectonic-reworked-seed42.png`: Tectonic Reworked alone in the official launcher (seed 42) |

## Build and test

Requirements: Rust (pinned by the SDK's toolchain, 1.99.1), `cargo-horizon-mod` installed from
the exact Horizon commit in `horizon-mod.toml`, Python 3, `cargo fmt`/`clippy`.

```sh
cargo horizon-mod check                 # fetch the pinned SDK and check the project
python3 tools/verify_packs.py           # check committed packs
cargo fmt -- --check
cargo clippy --all-targets -- -D warnings
cargo test                              # 6 native config tests
cargo horizon-mod build
cargo horizon-mod check target/horizon-mod/tectonic_reworked.hmod
```

`cargo test` and `cargo clippy` use the SDK fetched into `.horizon/sdk/` (gitignored). Do not add
a `rust-toolchain.toml`; the pinned SDK controls the toolchain.

### Regenerating the data packs

The packs are committed so a GitHub source archive is self-contained. To regenerate them from
the upstream jar (optional; requires network):

```sh
./tools/fetch-upstream.sh              # Tectonic 3.0.32 jar into downloads/ (gitignored)
python3 tools/prepare_pack.py          # rewrites assets/tectonic_reworked/datapacks/
python3 tools/verify_packs.py
```

Terralith tooling and its upstream fetch script live in the private `Awin-G/horizon-terralith`
repository; **do not commit Terralith data or packages here.**

## Pinned upstream

| Component | Version | Source / checksum |
|---|---|---|
| Tectonic | `3.0.32+26.3` (Fabric) | Modrinth `tRBGDcCT`; SHA-256 in `tools/fetch-upstream.sh` |
| Terratonic overlay | bundled in Tectonic 3.0.32 | extracted from the same jar |
| Horizon | `c666da0ce8ba97d5542e9d321d40f9df10455e29` | pinned in `horizon-mod.toml` |
| Horizon Mixins | `e59da9094f0c2fdda6c627fe9eff22dec6a906f0` | pinned in `horizon-mod.toml` |
| Terralith | `2.6.5+26.3` (local-only, not distributed) | Modrinth `aGE3hYAA` |

## Licence and credits

- Original Tectonic and Terratonic data/code: **Apollo and Tectonic contributors**, MIT
  (`LICENSE-TECTONIC`, `NOTICE.md`). Converted data packs are included under that licence.
- Horizon port, conversion tooling and native code: **Awin-G**, MIT (`LICENSE`).
- Terralith (not included): Stardust Labs, Stardust Labs License; see `NOTICE.md`.
- Minecraft is a trademark of Mojang Synergies AB / Microsoft. No Mojang code, assets or game
  data tables are included. This project is an independent add-on, not affiliated with the
  Horizon maintainers.
