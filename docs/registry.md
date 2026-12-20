# Registry and repository conventions

Notes from cloning official registered projects (`lavoide/horizon-ports`,
`Pierddev/jade-horizon`, `horizon-mod-template`), reading the modding book's
`how-to/publish.md` / `reference/registry-index.md`, the `horizon-mods` registry repository, and
the `cargo-horizon-mod` / launcher checks at Horizon `c666da0` (the engine pinned in the
current `horizon-mods` `.github/horizon-rev` is `11cd443`; `c666da0` is the nightly the official
launcher currently runs).

## What an official registered mod repository looks like

- **One mod per installable project.** A repository root is a flat Cargo/Horizon project
  (`horizon-mod.toml`, `Cargo.toml`, `Cargo.lock`, `src/`, optional `data/` `assets/`,
  `README.md`, `LICENSE`, `NOTICE`, `icon.png`), as in `jade-horizon` and
  `horizon-holdfast`; or one directory per mod in a monorepo, as in `lavoide/horizon-ports`.
  The source URL in the registry entry can point at a subdirectory.
- **Exact SDK pin.** `horizon-mod.toml` pins `[native] horizon` and `mixins` to the exact
  signed SDK build; `Cargo.toml` depends on `horizon-mod-api` through
  `.horizon/sdk/api/crates/horizon-mod-api` (gitignored, fetched by `cargo horizon-mod`).
  Native mods are rebuilt by the launcher against the signed SDK for that exact pin.
- **Self-contained release `.hmod`.** A native `.hmod` is a zip source package: manifest,
  `Cargo.toml`/`Cargo.lock`, `src/**`, root `README*`/`LICENSE*`/`NOTICE*`, `icon.png`, all
  `assets/**` and `data/**`, plus `uses.json` written by `cargo horizon-mod build`. The
  package check refuses unexpected files: in particular any other `.toml` or `.rs` file under
  the project root. Everything needed at runtime must be in the package (our converted
  Tectonic packs are committed under `assets/` for this reason).
- **Conventional metadata.** `horizon-mod.toml` carries `id`, `name`, `version`,
  `description`, `authors`, `license`, `api`, `side`, `capabilities`; native mods may carry
  `ported_from`, `homepage`, `credits`, `license_url`; `namespaces` declares any resource
  namespaces beyond the mod id (we use `namespaces = ["tectonic"]` for the bundled packs).
- **Licence and notice.** Every package carries its licence text and third-party notices;
  `cargo horizon-mod check` warns when a package under an MIT/Apache-style licence has no
  `LICENSE`/`COPYING`/`NOTICE` file. Registries refuse redistributed content under a licence
  that forbids it, and refuse Mojang code/assets/data tables.
- **Release + registry entry.** Each published version is a GitHub release asset (plain
  `.hmod` name) pinned by SHA-256 in the registry entry (or, under the newer repository-linked
  flow, read from the repository's releases). `cargo horizon-mod check <file>` validates the
  package without running mod code.
- **CI.** The official template runs `cargo horizon-mod check`, `cargo fmt --check`,
  `cargo clippy --all-targets -- -D warnings`, `cargo test`, `cargo horizon-mod build` and
  `cargo horizon-mod check target/horizon-mod/<id>.hmod` from the pinned commit. `.github/workflows/ci.yml`
  here mirrors that and adds `tools/verify_packs.py`.

Note on the mixins pin: the `c666da0` source's built-in mixins tool constant is
`4b21053b491513f3991272cca1898e39889de06c`, but the official releases list served to the
launcher currently pins only `horizon-mixins@e59da9094f0c2fdda6c627fe9eff22dec6a906f0`, and the
launcher refuses `4b21053b` with "isn't used until a list does". This mod implements no mixins
or modules, so it pins the list-backed `e59da909` revision, which both `cargo-horizon-mod`
(accepted as `native-1/c666da0.../e59da909...`) and the launcher's native-build accept. If
Horizon later pins `4b21053b` in its releases list, update the pin with
`cargo horizon-mod update --horizon c666da0ce8ba97d5542e9d321d40f9df10455e29`.

Note on `cargo-horizon-mod` trust data: a freshly installed tool used its own stale
`~/.local/share/horizon/cargo-horizon-mod/dist` records and refused the SDK release signature
until the records were refreshed (we copied the official launcher's current
`dist/<roles-hash>/{roles,releases,registry}.json` there). If `sdk-c666da0...'s signature
doesn't match Horizon's release key` appears, refresh the tool's trust records rather than
bypassing verification.

## Registry entry rules (current `horizon-mods` flow)

`mods/<id>.toml`, where `<id>` is the manifest's `id` and the file name is `<id>.toml`:

- `kind = "native-mod"`; `id` must be `[a-z0-9_]{1,64}` and unique. **`tectonic` is already
  owned by `AdLf0208`**, so this port uses `tectonic_reworked`. `terralith` is not published.
- `summary` ≤ 160 characters; `description` Markdown, 50–10,000 characters; `license` an SPDX
  expression; `source` an `https://` URL; `owners` GitHub logins; `owner_ids` numeric GitHub
  ids in the same order (ours: `Awin-G` / `142309999`).
- `icon = "icons/<id>.png"`: square PNG, 64–1024 px, ≤ 256 KiB, stored in the registry repo
  (ours: `registry/icons/tectonic_reworked.png`).
- `categories` 1–3 from the kind's list (`worldgen`, `utility`); `tags` up to 10 lowercase.
- `[[versions]]`: `version`, `published` (`YYYY-MM-DD`), `game = "26.3"`, `file` name,
  `sha256` lowercase hex, `changelog`; the file must be a GitHub release download URL of the
  project's own repository, linked in the PR description.
- Optional signing: a minisign key in the entry binds later versions; not set for 0.1.0
  (unsigned, reported as such).
- PR workflow: attach the `.hmod` to a GitHub release; open a PR adding
  `mods/<id>.toml` and `icons/<id>.png`; put the release download URL in the PR description
  (`scripts/stage.py` reads it as data); the `stage` workflow downloads and checks the file,
  stages it as `<sha256>.hmod`; the check workflow builds a candidate index; reviewers read
  the entry and native source, then merge.

### Repository-linked flow (new engine, mid-cutover)

The `c666da0` engine already understands `repo = "owner/name"` entries, a repository-root
`horizon-registry.toml` page file (`name`, `summary`, `description`, `authors`, `license`
only), and reading releases into `<registry>/versions/<id>.json`. The live `horizon-mods`
workflows at `11cd443` still use explicit `[[versions]]` records (`scripts/sync_releases.py`
is not present on `main`), and the `c666da0` packer rejects a root `horizon-registry.toml` as
an unexpected package path. Our page file is therefore kept at
`registry/horizon-registry.toml.txt`; move it to the repository root in the release tag only
after the engine used for packaging accepts it, and keep the explicit `[[versions]]` entry
until the registry cutover is active.

## Our submission kit

- [`../registry/mods/tectonic_reworked.toml.txt`](../registry/mods/tectonic_reworked.toml.txt) —
  entry; copy to `mods/tectonic_reworked.toml`; fill `<SHA256>`/`<SIZE>`.
- [`../registry/icons/tectonic_reworked.png`](../registry/icons/tectonic_reworked.png) —
  copy to `icons/tectonic_reworked.png`.
- [`../registry/pr-body.md`](../registry/pr-body.md) — PR description with the release link.
- [`../registry/horizon-registry.toml.txt`](../registry/horizon-registry.toml.txt) — page
  file for the repository-linked flow.
- Release: `v0.1.0`, asset
  `https://github.com/Awin-G/horizon-tectonic-reworked/releases/download/v0.1.0/tectonic_reworked-0.1.0.hmod`.

Submission steps:

```sh
# in a fork/clone of horizon-rust/horizon-mods
cp <this repo>/registry/mods/tectonic_reworked.toml.txt mods/tectonic_reworked.toml
cp <this repo>/registry/icons/tectonic_reworked.png icons/tectonic_reworked.png
# fill sha256/size from the release asset, then commit and open a PR with registry/pr-body.md
```

Before opening the PR, validate locally with the checker pinned by `horizon-mods`:
`cargo horizon-mod check <release.hmod>` (c666da0 checker) and, from a checkout of
`horizon-mods`, `cargo horizon-mod registry build . --files <dir> --out /tmp/index.json` or
`cargo horizon-mod registry check base head --files <dir>`.

## Runtime verification in the official launcher

With launcher 0.2.111 (nightly `c666da0`) in an isolated launcher/game folder, Add from GitHub resolved the
release asset, native-build succeeded (`left_out: []`), and a headless seed-42 launch reached playing and
generated chunks with no worldgen errors or data-pack warnings. Spawn was `[-47.5, 90.0, 400.5]`; a native
build without the mod spawns at `[-31.5, 71.0, 0.5]` on the same seed. After review flagged copied Mojang
tables, the package was rebuilt without Tectonic's vanilla-identical noise settings, material rules, aquifer
functions and unread tags; the terrain still applies through the density overrides and the same spawn
difference was re-verified on the cleaned package. Two launcher findings to remember when testing native mods:
a pack location's namespace must equal the package id (`assets/tectonic_reworked`, not `assets/tectonic`),
and a qualified density-type id needs the namespace declared (`namespaces = ["tectonic"]` for
`tectonic:config_constant`). Also, native mods are baked into a native build: setting
`mod.tectonic_reworked:false` in `horizon-mods.txt` does not unload an already built native module; build a
control version without it instead.

## What changed here to match

- Rebuilt the public repository as a **single flat Tectonic Reworked native mod** at the repo
  root, targeting the official Horizon `c666da0` nightly with the official SDK and
  `cargo-horizon-mod`; the old local API patch is no longer required.
- Committed the converted Tectonic base/Terratonic packs (MIT) unchanged from the converter
  output, added a licence/notice set, icon, README, CHANGELOG, CI, unit tests and pack checks.
- Removed Terralith from the distributed project (Stardust Labs License); its local tooling
  lives in the private `Awin-G/horizon-terralith` repository and in the workspace archive.
- Added this registry kit and release asset so the repository is installable from GitHub
  and ready for a `horizon-mods` PR.
