#!/usr/bin/env python3
"""Stage Tectonic 3.0.32's worldgen as a Horizon-readable data pack.

Input: the upstream Tectonic 3.0.32 Fabric jar (downloaded separately).
Output: assets/tectonic_reworked/datapacks/{tectonic,terratonic}/ inside this mod
package; the native mod registers them as server data packs.

What this does:
- splits the jar into the Tectonic base pack (`resourcepacks/tectonic/data`)
  and a separate Terratonic overlay pack (`overlay.terratonic/data`), which
  the native mod only enables while Terralith is enabled;
- leaves out the jar's copies of vanilla Minecraft data: Tectonic's
  `noise_settings/overworld.json` repeats vanilla's spawn_target/noise_router/
  material_rule/noise tables (only its aquifers and debug functions differ),
  its five material-rule files are byte-for-byte vanilla, and its aquifer
  density functions are referenced only by that noise-settings override.
  Horizon already has the game's own noise settings and material rules, so the
  Tectonic density overrides still drive terrain without redistributing any
  Mojang table. The two unreferenced `data/tectonic/tags/` files are dropped
  too (the generator does not read them);
- leaves `tectonic:config_constant` nodes in the JSON; the native mod resolves
  them at worldgen-data load time (defaults from Tectonic 3.0.32, overridable
  per key with `TECTONIC_<KEY>` environment variables);
- evaluates the remaining default Tectonic 3.0.32 config into vanilla nodes:
    * tectonic:config_noise    -> minecraft:noise with shifts
    * tectonic:config_clamp    -> minecraft:clamp with its two constant
      bounds evaluated to numbers (vanilla clamp takes constants only)
- rewrites the pre-26.3 `firstOctave`/`amplitudes` spelling found in one
  Terratonic noise definition to 26.3's `base_octave`/`octave_count` fields;
- replaces the one unsupported material condition `lithostitched:slope` with
  vanilla `minecraft:steep`;
- drops the Lithostitched modifier files and the three underground-river
  decorative placed features whose placement uses `lithostitched:condition`
  / `sample_density` / `noise_slope` (Horizon has no data-pack support for
  those placement conditions yet). Terrain carving and density shaping stay.

No Java code is read; only the jar's data files are used.
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
MOD = HERE.parent
# Upstream jars are not committed; `tools/fetch-upstream.sh` puts them here.
DEFAULT_JAR = (
    MOD
    / "downloads"
    / "terralith-tectonic"
    / "tectonic-3.0.32-fabric-26.3.jar"
)
# Under assets/ so the content loader does not scan the nested packs as content
# data; `add_pack_finders` registers the base pack, and the Terratonic overlay
# pack when Terralith is enabled.
PACK = MOD / "assets" / "tectonic_reworked" / "datapacks" / "tectonic"
OVERLAY_PACK = MOD / "assets" / "tectonic_reworked" / "datapacks" / "terratonic"

# Upstream files that are copies of vanilla Minecraft data or are not read by
# Horizon, left out so the package redistributes no Mojang tables:
# - noise_settings/overworld.json: vanilla spawn_target, noise, noise_router,
#   material_rule and debug values (Tectonic only changes aquifers and debug
#   labels; its terrain changes live in the density_function overrides, which
#   vanilla's noise settings already reference);
# - the five material_rule files (identical to vanilla);
# - the aquifer density functions (only referenced by the dropped settings);
# - the two unreferenced data/tectonic/tags files (one triggers "not read").
DROPPED_FILES = {
    "data/minecraft/worldgen/noise_settings/overworld.json",
}
DROPPED_PREFIXES = (
    "data/minecraft/worldgen/material_rule/",
    "data/minecraft/worldgen/density_function/overworld/aquifers/",
    "data/tectonic/tags/",
)


# Tectonic 3.0.32 config constants are resolved at runtime by the native
# `tectonic:config_constant` DensityFunction type (src/lib.rs). Only min_y and
# max_y are still needed here, for the two numeric bounds of the build-time
# expanded `config_clamp` node (vanilla `minecraft:clamp` takes constants only).
# Keep these in sync with CONFIG_DEFAULTS in src/lib.rs.
MIN_Y = -64
MAX_Y = 320

# NoiseState (scale, multiplier, offset, smoother_scaling) by config name.
NOISE_STATE = {
    "continents": (0.13, 1.0, 0.0, False),
    "erosion": (0.25, 1.0, 0.0, False),
    "ridge": (0.25, 1.0, 0.0, False),
    "island": (0.11, 1.0, 0.0, False),
    "temperature": (0.25, 1.0, 0.0, False),
    "vegetation": (0.25, 1.0, 0.0, False),
}


class Unsupported(Exception):
    pass


def config_noise(node: dict) -> dict:
    key = node["key"]
    if key not in NOISE_STATE:
        raise Unsupported(f"unknown tectonic config noise key {key!r}")
    scale, multiplier, offset, smoother = NOISE_STATE[key]
    if smoother:
        raise Unsupported("smootherScaling is not enabled in the default config")
    out: dict = {
        "type": "minecraft:noise",
        "noise": node["noise"],
        "xz_scale": scale,
        "y_scale": 0,
    }
    sx = convert(node.get("shift_x", 0))
    sz = convert(node.get("shift_z", 0))
    if sx not in (0, 0.0):
        out["shift_x"] = sx
    if sz not in (0, 0.0):
        out["shift_z"] = sz
    if multiplier != 1.0:
        out = {"type": "minecraft:mul", "left": multiplier, "right": out}
    if offset != 0.0:
        out = {"type": "minecraft:add", "left": out, "right": offset}
    return out


def config_clamp_bound(value):
    """Evaluate a config_clamp bound to a number.

    Tectonic's `tectonic:config_clamp` takes density functions for its bounds;
    vanilla `minecraft:clamp` takes numbers. The two references used by 3.0.32
    are the min/max offset constants, which are pure functions of min_y/max_y.
    """
    if isinstance(value, str):
        if value == "tectonic:__constants/min_offset":
            return 0.0078 * (-25 + MIN_Y)
        if value == "tectonic:__constants/max_offset":
            return 0.0078 * (-80 + MAX_Y)
        raise Unsupported(f"non-constant config_clamp bound {value!r}")
    return convert(value)


def convert(value):
    if isinstance(value, list):
        return [convert(v) for v in value]
    if not isinstance(value, dict):
        return value
    kind = value.get("type")
    if kind == "tectonic:config_constant":
        # Kept as a node; the native mod resolves it from CONFIG_DEFAULTS (or
        # TECTONIC_<KEY> environment overrides) when worldgen data loads.
        return value
    if kind == "tectonic:config_noise":
        return config_noise(value)
    if kind == "tectonic:config_clamp":
        return {
            "type": "minecraft:clamp",
            "input": convert(value["input"]),
            "min": config_clamp_bound(value["min"]),
            "max": config_clamp_bound(value["max"]),
        }
    if kind == "lithostitched:slope":
        return {"type": "minecraft:steep"}
    if kind == "tectonic:config":
        raise Unsupported(f"config predicate left in data: {value}")
    return {key: convert(item) for key, item in value.items()}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--jar", type=Path, default=DEFAULT_JAR)
    parser.add_argument("--output", type=Path, default=PACK)
    parser.add_argument("--overlay-output", type=Path, default=OVERLAY_PACK)
    args = parser.parse_args()
    jar: Path = args.jar
    if not jar.is_file():
        print(f"Tectonic jar not found: {jar}", file=sys.stderr)
        return 1

    out: Path = args.output
    overlay_out: Path = args.overlay_output
    for root in (out, overlay_out):
        if root.exists():
            shutil.rmtree(root)
        root.mkdir(parents=True)

    prefix = "resourcepacks/tectonic/"
    with zipfile.ZipFile(jar) as zf:
        for name in zf.namelist():
            if not name.startswith(prefix) or name.endswith("/"):
                continue
            rel = name[len(prefix) :]
            if rel in DROPPED_FILES or any(rel.startswith(p) for p in DROPPED_PREFIXES):
                continue
            if rel.startswith("overlay.terratonic/data/"):
                target = overlay_out / rel[len("overlay.terratonic/") :]
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(zf.read(name))
            elif rel.startswith("data/"):
                target = out / rel
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(zf.read(name))
        if "LICENSE" in zf.namelist():
            (MOD / "licenses").mkdir(parents=True, exist_ok=True)
            (MOD / "licenses" / "tectonic-LICENSE").write_bytes(zf.read("LICENSE"))

    # Lithostitched modifiers are evaluated above; the feature placement
    # conditions they feed are not supported by Horizon's data-pack loader.
    for root in (out, overlay_out):
        for rel in (
            "data/tectonic/lithostitched",
            "data/tectonic/worldgen/feature/underground_river",
            "data/tectonic/worldgen/placed_feature/underground_river",
        ):
            shutil.rmtree(root / rel, ignore_errors=True)

    problems: list[str] = []
    for root, label in ((out, "base"), (overlay_out, "terratonic")):
        for path in sorted((root / "data").rglob("*.json")):
            try:
                doc = json.loads(path.read_text(encoding="utf-8"))
                # A few Terratonic overlay noise files still use the pre-26.3
                # `firstOctave`/`amplitudes` spelling. Horizon decodes 26.3's
                # `base_octave`/`octave_count`/`amplitude_modifiers` directly.
                if (
                    isinstance(doc, dict)
                    and "/worldgen/noise/" in path.as_posix()
                    and "firstOctave" in doc
                    and "amplitudes" in doc
                ):
                    amplitudes = doc["amplitudes"]
                    doc = {
                        "base_octave": doc["firstOctave"],
                        "octave_count": len(amplitudes),
                        "amplitude_modifiers": amplitudes,
                        "normalize": "legacy",
                    }
                doc = convert(doc)
            except Unsupported as error:
                problems.append(f"{label}:{path.relative_to(root)}: {error}")
                continue
            except (UnicodeDecodeError, json.JSONDecodeError) as error:
                problems.append(f"{label}:{path.relative_to(root)}: {error}")
                continue
            path.write_text(
                json.dumps(doc, ensure_ascii=False, separators=(",", ":")) + "\n",
                encoding="utf-8",
            )

        for path in sorted((root / "data").rglob("*.json")):
            text = path.read_text(encoding="utf-8")
            residual = (
                "lithostitched:" in text
                or "tectonic:config_noise" in text
                or "tectonic:config_clamp" in text
                or '"type":"tectonic:config"' in text
            )
            if residual:
                problems.append(f"{label}:{path.relative_to(root)}: residual custom type")

        meta = {
            "pack": {
                "description": (
                    "Tectonic 3.0.32+26.3 (Horizon replica base data pack)"
                    if label == "base"
                    else "Terratonic 3.0.31 (Horizon replica Terralith compatibility overlay)"
                ),
                "min_format": 121,
                "max_format": 121,
            }
        }
        (root / "pack.mcmeta").write_text(json.dumps(meta, indent=2) + "\n")

    if problems:
        for problem in problems:
            print(f"unsupported: {problem}", file=sys.stderr)
        return 1

    base_files = sum(1 for _ in out.rglob("*") if _.is_file())
    overlay_files = sum(1 for _ in overlay_out.rglob("*") if _.is_file())
    print(f"Staged Tectonic base pack: {out} ({base_files} files)")
    print(f"Staged Terratonic overlay pack: {overlay_out} ({overlay_files} files)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
