# Notices and third-party works

This repository publishes **Tectonic Reworked** (`tectonic_reworked`): a
Horizon 26.3 worldgen port of Tectonic 3.0.32. The original source code, tools
and documentation in this repository are MIT-licensed; see `LICENSE`.
Third-party works and their licences are listed below.

## Tectonic / Terratonic

- Author: Apollo and Tectonic contributors
- Project: <https://modrinth.com/mod/tectonic>
- Source: <https://github.com/Apollounknowndev/tectonic>
- Version used: `3.0.32+26.3` (`tectonic-3.0.32-fabric-26.3.jar`, Modrinth
  version `tRBGDcCT`; SHA-256 pinned in `tools/fetch-upstream.sh`)
- Licence: MIT (Modrinth project metadata; the upstream GitHub repository has
  no standalone LICENSE file, so `LICENSE-TECTONIC` carries the standard MIT
  text and copyright notice)
- Included here: the converted base worldgen data pack
  (`assets/tectonic_reworked/datapacks/tectonic`) and Terratonic compatibility overlay
  (`assets/tectonic_reworked/datapacks/terratonic`), under the MIT licence. The
  original jar is not included; `tools/fetch-upstream.sh` downloads it so the
  packs can be regenerated.
- Changes from upstream: converted Tectonic config density nodes to vanilla
  and native nodes, adapted data to Horizon's pack format, omitted three
  decorative underground-river placed features whose Lithostitched placement
  conditions Horizon does not support, and left out Tectonic's copies of
  vanilla Minecraft data (its noise-settings override that repeats vanilla's
  spawn_target/noise_router/material_rule tables, five verbatim vanilla
  material-rule files, the aquifer functions only that override references,
  and two unread tag files). No Mojang game-data table is redistributed. See
  `docs/tectonic.md`.

## Terralith (not distributed)

- Author: Stardust Labs (Starmute, catter1, Apollo, TheKingWhale and
  contributors)
- Project: <https://modrinth.com/mod/terralith>
- Version referenced locally: `2.6.5+26.3`
- Licence: Stardust Labs License <https://github.com/Stardust-Labs-MC/license>

**No Terralith data, jar or generated pack is included in this repository or
in any release.** The Stardust Labs License forbids redistributing Terralith
or modified versions of it in any standalone form. The Tectonic Terratonic
overlay names Terralith biomes/density functions only so Tectonic can coexist
with a locally installed Terralith; it does not contain Terralith code or
data. Local Terralith conversion tooling is kept out of the installable mod
(private repository `Awin-G/horizon-terralith`) and is for personal use only.

## Horizon and Minecraft

- [Horizon](https://github.com/horizon-rust/horizon) is the Rust Minecraft
  26.3 runtime this project targets. This project is an independent add-on and
  is not affiliated with the Horizon maintainers.
- Minecraft is a trademark of Mojang Synergies AB / Microsoft. No Mojang code,
  assets or game data tables are included in this repository.

## Screenshots

The screenshot under `screenshots/` was captured with Tectonic Reworked alone in
a seed-42 world. In-game content shown belongs to its respective authors
(Mojang, Apollo/Tectonic); it is not part of the distributed data. Combined
Terralith+Tectonic screenshots are kept in the private Terralith repository.
