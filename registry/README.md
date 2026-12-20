# Registry submission kit

This folder holds drafts for submitting **Tectonic Reworked** to
[`horizon-rust/horizon-mods`](https://github.com/horizon-rust/horizon-mods). The `.toml`
files are stored as `.toml.txt` because the pinned `c666da0` packer refuses any `.toml`
file under the project root outside the package (see `docs/registry.md`).

| File | Use |
|---|---|
| `mods/tectonic_reworked.toml.txt` | Copy to `mods/tectonic_reworked.toml` in the registry PR, filling `<SHA256>`/`<SIZE>` |
| `icons/tectonic_reworked.png` | Copy to `icons/tectonic_reworked.png` in the registry PR (square 256×256 PNG, 18.9 KiB) |
| `pr-body.md` | Pull request description; it links the release asset so the `stage` workflow can fetch and stage it |
| `screenshots/01-seed42.png` | Copy to `screenshots/tectonic_reworked/01-seed42.png` in the registry PR |
| `horizon-registry.toml.txt` | Repository page file for the repository-linked registry flow: copy to `horizon-registry.toml` at the repo root in the newest release tag once the engine's packer accepts it |

The release asset is attached to tag `v0.1.0`:
<https://github.com/Awin-G/horizon-tectonic-reworked/releases/download/v0.1.0/tectonic_reworked-0.1.0.hmod>.
See [`../docs/registry.md`](../docs/registry.md) for the full checklist and the official
conventions this repository follows.
