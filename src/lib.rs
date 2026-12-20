//! Tectonic Reworked: Tectonic 3.0.32 worldgen for Horizon 26.3.
//!
//! Tectonic's terrain is vanilla density functions, noise router entries and
//! material rules, so this native mod carries its worldgen data as two
//! bundled data packs. `tools/prepare_pack.py` evaluates the default Tectonic
//! 3.0.32 config into the JSON (`tectonic:config_noise` / `config_clamp` ->
//! vanilla nodes; `tectonic:config_constant` stays a native node):
//! - `datapacks/tectonic`: Tectonic's base worldgen (works on its own);
//! - `datapacks/terratonic`: the Terratonic compatibility overlay, registered
//!   above the base pack only while Terralith is enabled.
//!
//! Native code migration, step 1: `tectonic:config_constant` is a
//! [`DensityFunctionType`] implemented here. Its defaults are Tectonic
//! 3.0.32's `ConfigState` defaults and each can be overridden at runtime with
//! `TECTONIC_<KEY>` (for example `TECTONIC_VERTICAL_SCALE=1.5`); `min_y` and
//! `max_y` stay fixed because the build-time clamp bounds use them.
//!
//! Horizon's data-pack loader currently has no Lithostitched placement
//! conditions (`lithostitched:condition`, `sample_density`, `noise_slope`), so
//! the three decorative underground-river placed features are left out of the
//! pack; the underground-river terrain carving itself remains active.
use mod_api::{
    AddPackFindersEvent, DensityFunction, DensityFunctionType, Hooks, HostSide, Identifier,
    PackPosition, PackRegistration, PackType, Registrar, RegistrationContext, Text, serde_json,
};
use std::sync::Arc;

/// Default Tectonic 3.0.32 `ConfigState` constants, used by the native
/// `tectonic:config_constant` density node.
const CONFIG_DEFAULTS: [(&str, f64); 19] = [
    ("vertical_scale", 1.125),
    ("elevation_boost", 0.0),
    ("min_y", -64.0),
    ("max_y", 320.0),
    ("lava_tunnels", 1.0),
    ("ocean_offset", -0.8),
    ("flat_terrain_skew", 0.1),
    ("underground_rivers", 1.0),
    ("rolling_hills", 1.0),
    ("jungle_pillars", 1.0),
    ("ocean_depth", -0.22),
    ("deep_ocean_depth", -0.45),
    ("depth_cutoff_start", 0.1),
    ("depth_cutoff_size", 0.1),
    ("cheese_enabled", 1.0),
    ("cheese_additive", 0.27),
    ("noodle_enabled", 1.0),
    ("noodle_additive", -0.075),
    ("spaghetti_enabled", 1.0),
];

fn config_value(key: &str) -> Result<f32, String> {
    config_value_with(key, |name| std::env::var(name))
}

/// Resolve a `config_constant` key against the defaults and an environment
/// lookup. Split from [`config_value`] so the rules are unit-testable without
/// touching the process environment.
fn config_value_with(
    key: &str,
    env: impl Fn(&str) -> Result<String, std::env::VarError>,
) -> Result<f32, String> {
    let Some(&(_, default)) = CONFIG_DEFAULTS.iter().find(|(name, _)| *name == key) else {
        return Err(format!("unknown tectonic config_constant key {key:?}"));
    };
    let env_name = format!("TECTONIC_{}", key.to_ascii_uppercase());
    match env(&env_name) {
        Err(std::env::VarError::NotPresent) => Ok(default as f32),
        Err(std::env::VarError::NotUnicode(_)) => Err(format!("{env_name} is not valid Unicode")),
        Ok(_) if key == "min_y" || key == "max_y" => Err(format!(
            "{env_name}: {key} is still baked into the build-time config_clamp \
             bounds; change both tools/prepare_pack.py and CONFIG_DEFAULTS instead"
        )),
        Ok(raw) => {
            let value: f64 = raw
                .trim()
                .parse()
                .map_err(|_| format!("{env_name}: expected a finite number, got {raw:?}"))?;
            if !value.is_finite() || value.abs() > 1_000_000.0 {
                return Err(format!(
                    "{env_name}: value must be finite and within +/-1000000"
                ));
            }
            Ok(value as f32)
        }
    }
}

/// `{"type":"tectonic:config_constant","key":"vertical_scale"}`: a constant
/// density value resolved from the Tectonic config defaults / environment.
struct ConfigConstant;

impl DensityFunctionType for ConfigConstant {
    fn decode(&self, json: &str) -> Result<Arc<dyn DensityFunction>, String> {
        let node: serde_json::Value = serde_json::from_str(json)
            .map_err(|error| format!("tectonic:config_constant: {error}"))?;
        let key = node
            .get("key")
            .and_then(serde_json::Value::as_str)
            .ok_or_else(|| "tectonic:config_constant: missing string key".to_owned())?;
        Ok(Arc::new(ConfigValue {
            value: config_value(key)?,
        }))
    }
}

struct ConfigValue {
    value: f32,
}

impl DensityFunction for ConfigValue {
    fn range(&self) -> [f32; 2] {
        [self.value, self.value]
    }

    fn varies_with_y(&self) -> bool {
        false
    }

    fn sample(&self, _position: [i32; 3], _seed: i64) -> f32 {
        self.value
    }
}

#[derive(Default)]
struct Tectonic;

#[mod_api::horizon_mod]
impl Hooks for Tectonic {
    fn register(&self, registrar: &mut dyn Registrar, _: &RegistrationContext) {
        registrar.register_density_function_type("tectonic:config_constant", ConfigConstant);
    }

    fn add_pack_finders(&self, _host: HostSide<'_>, event: &mut AddPackFindersEvent<'_>) {
        let mut base = PackRegistration::new(
            Identifier::parse("tectonic_reworked:assets/tectonic_reworked/datapacks/tectonic")
                .expect("static pack location"),
            PackType::ServerData,
            Text::literal("Tectonic"),
        );
        base.always_active = true;
        base.hidden = true;
        // Above Terralith: Tectonic's Overworld density functions, noise
        // settings and material rules must win over shared vanilla ids.
        base.position = PackPosition::Top;
        let _ = event.packs.add_pack_finders(base);

        // Terratonic's overlay names Terralith biomes, noise and density
        // functions, so it is only enabled while Terralith is enabled.
        // The discovery host is a stub at this point (Host::on panics there),
        // so read the installed code inventory the dispatcher has already
        // populated. mod_index_on is false while the mod is switched off.
        let terralith_on = mod_api::__private::mod_index("terralith")
            .is_some_and(mod_api::__private::mod_index_on);
        if !terralith_on {
            return;
        }
        let mut compat = PackRegistration::new(
            Identifier::parse("tectonic_reworked:assets/tectonic_reworked/datapacks/terratonic")
                .expect("static pack location"),
            PackType::ServerData,
            Text::literal("Tectonic: Terratonic compatibility"),
        );
        compat.always_active = true;
        compat.hidden = true;
        // Same priority as the base pack; repository ids sort the base pack
        // first (`.../tectonic`) and this overlay after (`.../terratonic`).
        compat.position = PackPosition::Top;
        let _ = event.packs.add_pack_finders(compat);
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn no_env(_: &str) -> Result<String, std::env::VarError> {
        Err(std::env::VarError::NotPresent)
    }

    fn env_with(
        name: &'static str,
        value: &'static str,
    ) -> impl Fn(&str) -> Result<String, std::env::VarError> {
        move |asked| {
            if asked == name {
                Ok(value.to_owned())
            } else {
                Err(std::env::VarError::NotPresent)
            }
        }
    }

    #[test]
    fn every_config_default_matches_tectonic_3_0_32() {
        assert_eq!(CONFIG_DEFAULTS.len(), 19);
        let expected = [
            ("vertical_scale", 1.125),
            ("elevation_boost", 0.0),
            ("min_y", -64.0),
            ("max_y", 320.0),
            ("lava_tunnels", 1.0),
            ("ocean_offset", -0.8),
            ("flat_terrain_skew", 0.1),
            ("underground_rivers", 1.0),
            ("rolling_hills", 1.0),
            ("jungle_pillars", 1.0),
            ("ocean_depth", -0.22),
            ("deep_ocean_depth", -0.45),
            ("depth_cutoff_start", 0.1),
            ("depth_cutoff_size", 0.1),
            ("cheese_enabled", 1.0),
            ("cheese_additive", 0.27),
            ("noodle_enabled", 1.0),
            ("noodle_additive", -0.075),
            ("spaghetti_enabled", 1.0),
        ];
        for (key, value) in expected {
            assert_eq!(
                config_value_with(key, no_env).unwrap(),
                value as f32,
                "{key}"
            );
        }
    }

    #[test]
    fn env_override_is_trimmed_and_parsed() {
        assert_eq!(
            config_value_with(
                "vertical_scale",
                env_with("TECTONIC_VERTICAL_SCALE", " 2.5 ")
            )
            .unwrap(),
            2.5
        );
        assert_eq!(
            config_value_with("ocean_offset", env_with("TECTONIC_OCEAN_OFFSET", "-1.4")).unwrap(),
            -1.4
        );
    }

    #[test]
    fn unknown_keys_are_rejected() {
        let err = config_value_with("not_a_tectonic_key", no_env).unwrap_err();
        assert!(
            err.contains("unknown tectonic config_constant key"),
            "{err}"
        );
    }

    #[test]
    fn min_and_max_y_cannot_be_overridden_at_runtime() {
        for (key, env_name) in [("min_y", "TECTONIC_MIN_Y"), ("max_y", "TECTONIC_MAX_Y")] {
            let err = config_value_with(key, env_with(env_name, "0")).unwrap_err();
            assert!(
                err.contains("still baked into the build-time config_clamp"),
                "{err}"
            );
        }
    }

    #[test]
    fn invalid_overrides_are_rejected() {
        for value in ["nope", "NaN", "inf", "1e9"] {
            let err =
                config_value_with("vertical_scale", env_with("TECTONIC_VERTICAL_SCALE", value))
                    .unwrap_err();
            assert!(
                err.contains("expected a finite number") || err.contains("within +/-1000000"),
                "{value}: {err}"
            );
        }
    }

    #[test]
    fn config_constant_samples_its_value() {
        let value = ConfigValue { value: 1.125 };
        assert_eq!(value.range(), [1.125, 1.125]);
        assert!(!value.varies_with_y());
        assert_eq!(value.sample([0, 64, 0], 12345), 1.125);
    }
}
