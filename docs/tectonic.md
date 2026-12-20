# Tectonic Reworked：Tectonic 3.0.32 的 Horizon 复刻

> 本文是 `tectonic_reworked` 0.1.0 的设计、转换规则与验证记录（中文）。当前公开
> 发布面是 Tectonic only；Terralith 受 Stardust Labs License 限制，不随仓库或
> release 分发，相关本地工具链见私有仓库 `Awin-G/horizon-terralith` 与工作区归档。

把 **Tectonic 3.0.32+26.3** 的地形重塑移植到 Horizon（Rust 重写版 Minecraft，
当前 pin 在 Horizon commit `c666da0ce8ba97d5542e9d321d40f9df10455e29`，MC 26.3，
native API 0.2；Mixins pin `e59da9094f0c2fdda6c627fe9eff22dec6a906f0`）。

## 来源与版本

| 项 | 值 |
|---|---|
| 上游模组 | [Tectonic](https://modrinth.com/mod/tectonic) `3.0.32+26.3`（2026-10-25，稳定版） |
| 参考文件 | `tectonic-3.0.32-fabric-26.3.jar`（由 `tools/fetch-upstream.sh` 下载到 `downloads/terralith-tectonic/`，不随仓库分发；转换后的数据已作为 MIT 资产提交在 `assets/tectonic_reworked/datapacks/`） |
| 兼容参考 | `terratonic-datapack-3.0.31.zip`（Terratonic 3.0.31，仅用于核对兼容层） |
| 许可 | MIT（Modrinth 项目元数据；见 `LICENSE-TECTONIC` / `NOTICE.md`） |
| 搭配 | 可单独启用；本地装有 `terralith` 模组时自动叠加内置 Terratonic 兼容层（本仓库不分发 Terralith） |

> 为什么选 3.0.32：Tectonic `3.1.0+beta3` 的 `fabric.mod.json` 明写
> `"breaks": {"terralith": "*"}`，明确不兼容 Terralith；`3.0.31` 才重新支持
> Terralith，`3.0.32` 是其后最新稳定修复版。参考下载中还保留了 beta jar 与
> Lithostitched 2.0.6/2.0.8 供核对。

## 复刻方式

Tectonic 的全部行为都落在数据文件里（density_function、noise、noise_settings、
material_rule、洞穴/地下河密度、feature 等），所以这里同样把它做成
**数据包 + native 注册器**：

- `src/lib.rs`：native mod 注册两个整包数据包：
  - `assets/tectonic_reworked/datapacks/tectonic`：Tectonic 基础世界生成，始终启用，
    `position=Top`（在 Terralith 的 Bottom 之上，覆盖共享 `minecraft:` 文件）；
  - `assets/tectonic_reworked/datapacks/terratonic`：Terratonic 兼容层，仅在检测到
    `terralith` 模组处于启用状态时注册，`position=Top`。两个包的仓库 id
    字典序保证基础包先入、兼容层后入，从而兼容层覆盖基础包。
    检测用 `mod_api::__private::mod_index("terralith")` / `mod_index_on`：
    `add_pack_finders` 时 discovery host 是 stub（`Host::on` 会 panic），
    不能调用 host 方法。
- `tools/prepare_pack.py`：从上游 jar 生成两个包（不读 Java 类）：
  - 基础包取 `resourcepacks/tectonic/data/`；兼容层取
    `overlay.terratonic/data/`（与官方 Terratonic 3.0.31 datapack 的 overlay
    内容核对一致，仅 `cave/cheese.json` 与 `island_temperature.json` 有版本差）；
  - 默认配置为 Tectonic 3.0.32 `ConfigState` 默认值：`vertical_scale=1.125`、
    `min_y=-64`、`max_y=320`、`ocean_offset=-0.8`、`flat_terrain_skew=0.1`、
    `ocean_depth=-0.22`、`deep_ocean_depth=-0.45`、`depth_cutoff_start/size=0.1`、
    `cheese_additive=0.27`、`noodle_additive=-0.075`、lava_tunnels/underground_rivers/
    rolling_hills/jungle_pillars/cheese/noodle 等开关为 1。转换规则：
    - `tectonic:config_constant` → **保留为原生节点**，由 `src/lib.rs` 在
      worldgen 数据加载时解析（见下节 Native Rust 迁移进度）；
    - `tectonic:config_noise` → `minecraft:noise`（`xz_scale`/`y_scale`/
      `shift_x`/`shift_z`，默认 multiplier=1、offset=0）；
    - `tectonic:config_clamp` → `minecraft:clamp`，并把 `min`/`max` 的常量
      引用（`tectonic:__constants/min_offset`、`max_offset`）静态求值为数值
      （vanilla clamp 的 min/max 只接受常量，不接受密度函数引用）；
  - `lithostitched:slope` 材料条件 → `minecraft:steep`（Horizon 的近似）；
  - 丢弃 Horizon 不支持的 Lithostitched 修饰器（`data/tectonic/lithostitched`）
    与 3 个地下河装饰 placed feature（`underground_river` 的灯笼/地衣/冰）；
    地下河的地形密度与雕刻本身保留；
  - 把 overlay 中一个旧式噪声定义 `{"firstOctave": -8, "amplitudes": [...]}`
    转成 26.3 的 `{"base_octave": -8, "octave_count": 3,
    "amplitude_modifiers": [...], "normalize": "legacy"}`。该噪声未被引用，
    但会被注册表解码，不转换会让世界初始化报 `invalid world generation field:
    base_octave`；
  - 每个包生成 `pack.mcmeta`（pack format 121）。
- 数据包同样放在 `assets/.../datapacks/` 下，原因与 Terralith 相同（避开
  Horizon content 加载器对 `data/.../tags/` 的扫描）。

### 不复制原版数据（发布包合规）

Tectonic 3.0.32 的 `data/minecraft/worldgen/noise_settings/overworld.json` 与五个
`material_rule` 文件包含与 Minecraft 26.3 原版相同的表（`spawn_target`、`noise_router`、
`noise`、`material_rule`、`debug_functions` 等），按 Horizon 模组政策属于不可再分发的
Mojang 数据。转换器现在**不打包**这些内容：

- 跳过整个 `noise_settings/overworld.json`（其中只有 `aquifers` 与 `debug_functions`
  是 Tectonic 的改动）；原版 noise settings 的 `noise_router.final_density` 等本来就引用
  `minecraft:overworld/...`，因此 Tectonic 覆盖的密度函数仍然生效；
- 跳过 5 个与 vanilla 完全一致的 `material_rule` 文件（原版已有同样规则）；
- 跳过只被上述 settings 引用的 5 个 aquifer 密度函数（`overworld/aquifers/*`）；
- 跳过未被读取的 `data/tectonic/tags/**` 两个文件（也消除了 "generator does not read" 警告）。

代价：Tectonic 自定义的含水层函数与调试标签不生效（使用原版含水层）；地形、洞穴、地下河、
群系参数与地表形状不受影响。`tools/verify_packs.py` 会强制检查这些路径不再出现。

## Native Rust 迁移进度

目标是保留数据包作为注册表/内容层，把算法与配置逐步换成 native Rust 类型。
**第 1 步已完成：`tectonic:config_constant` 迁到 Rust。**

- `src/lib.rs` 注册了 `DensityFunctionType` 类型 `tectonic:config_constant`
  （`ConfigConstant` → `ConfigValue`）。JSON 里保留
  `{"type":"tectonic:config_constant","key":"..."}`，worldgen 数据加载时按
  `CONFIG_DEFAULTS` 解析（Tectonic 3.0.32 默认值）；base + Terratonic 共
  19 个文件、21 个节点走该原生类型。
- 可调 key 支持启动时用 `TECTONIC_<KEY>` 环境变量覆盖，例如：
  `TECTONIC_VERTICAL_SCALE=2.0 TECTONIC_OCEAN_OFFSET=-1.4`。
  `min_y`/`max_y` 暂不允许运行时覆盖（`config_clamp` 的两个数值边界仍在
  打包时由 Python 按默认值计算；设置这两个环境变量会得到明确报错，避免
  静默生成不一致地形）。
- 验证：联启、种子 12345，默认配置下世界正常加载，出生点与迁移前一致
  `(-9.5, 81, 174.5)`；加上 `TECTONIC_VERTICAL_SCALE=2.0
  TECTONIC_OCEAN_OFFSET=-1.4` 启动新世界后正常生成，出生点变为
  `(-35.5, 81, -8.5)`，日志无 worldgen 错误，确认环境覆盖在运行时生效。
- 仍未迁移：`config_noise`（需要原生 NormalNoise 实现）、`config_clamp`
  （当前 `DensityFunctionType` 还不能接收别的密度函数作为输入，因此
  `minecraft:clamp` 的常量边界仍在打包时展开）、以及 feature / structure /
  biome mapper / chunk generator 逻辑。后续按“自包含配置节点 → feature /
  structure → biome mapper → chunk generator”的顺序继续。

## 构建与运行

公开仓库中模组项目位于仓库根目录（flat project），构建走官方 `cargo-horizon-mod`：

```bash
cargo install --locked --git https://github.com/horizon-rust/horizon \
  --rev c666da0ce8ba97d5542e9d321d40f9df10455e29 cargo-horizon-mod
cargo horizon-mod check     # 首次运行会把签名 SDK 取到 .horizon/sdk/
cargo horizon-mod build     # 产出 target/horizon-mod/tectonic_reworked.hmod
cargo horizon-mod check target/horizon-mod/tectonic_reworked.hmod
```

在官方启动器里用 **Mods → Add from GitHub** 安装本仓库，或对本地源码执行
`horizon-launcher native-build . --instance "<实例>" --trust-native-code`；启动器会用
同一 pinned commit 的 signed SDK 编译。旧版本地 `run.sh`/`build.sh` 依赖本地 patch 与
旧目录布局，已不在公开仓库中（见私有仓库 `Awin-G/horizon-terralith`）。

重新生成数据包（可选）：

```bash
./tools/fetch-upstream.sh          # 下载并校验 Tectonic 3.0.32 jar 到 downloads/
python3 tools/prepare_pack.py      # 重写 assets/tectonic_reworked/datapacks/
python3 tools/verify_packs.py      # 离线校验
```

## 验证记录

- 单独启用 Tectonic：隔离目录无头启动，世界正常创建并生成 624 个区块；
  `worldgen data loaded` 无错误，无 Tectonic 相关警告；玩家出生点与
  Terralith/原版明显不同（说明 Tectonic 地形已生效）。
- 与 Terralith 联启：兼容层按 `terralith` 启用状态自动注册；同一 seed 12345
  下生成的出生点/biome 分布与单 Terralith 不同，联启世界生成 629 个区块无错误；
  `/locate biome terralith:highlands` 等与 Terralith 联调通过。
- 可见窗口实机：用户确认高地、秋色森林、法师塔、Skylands 浮空岛等正常；
  Terralith+Tectonic 联调历史截图保存在私有仓库 `Awin-G/horizon-terralith`。


## 官方启动器实机验证（0.1.0）

- 用官方启动器 0.2.111（nightly `c666da0`）从公开仓库 release 执行 **Add from GitHub** + `native-build`：
  包校验通过，native 构建 `left_out: []`。
- 无头启动新世界（种子 42）进入 playing 状态并生成区块；日志无 worldgen 错误、无数据包警告
  （移除未读取的 tags 后原来的 `world_preset` 警告也消失）；出生点 `[-47.5, 90.0, 400.5]`。
- 对照：同一 native 构建去掉 Tectonic 后同种子出生点 `[-31.5, 71.0, 0.5]`，地形明显不同，确认
  Tectonic 数据包生效。
- 注意：native 模组会烘焙进 native 构建；`horizon-mods.txt` 里关掉不会卸载它（对照构建是重新
  native-build 一个不含该模组的版本）。截图见 `screenshots/01-tectonic-reworked-seed42.png`。
## 已知限制 / 差异

- 没有重写 Java 逻辑；`config_*` 系列密度节点是在构建时按默认配置展开成
  原版节点的（`config_constant` 已迁到 Rust，见上节），因此**没有游戏内
  配置界面**。`vertical_scale`、`ocean_offset` 等可在启动时用
  `TECTONIC_<KEY>` 覆盖；其余需改 `CONFIG_DEFAULTS` / `prepare_pack.py`
  后重跑 `./build.sh`。`min_y`/`max_y` 仍需同时改两处默认值。
- **Lithostitched 放置条件未复刻**：Horizon 数据包加载器不支持
  `lithostitched:condition` / `sample_density` / `noise_slope`，所以
  `underground_river` 的三个装饰 placed feature（灯笼、地衣、冰）被省略；
  地下河地形雕刻、`lithostitched:slope` 近似的 `minecraft:steep` 仍在。
  另外 Terralith 的 `lithostitched:slope` 是近似的，部分陡坡表面材质可能与
  上游不完全一致。
- **Terralith 额外地形兼容**：官方 3.0.32 的 `overlay.terratonic` 带有
  `tectonic:base_terrain`（`max(tectonic:sloped_cheese,
  terralith:overworld/extra_terrain_sum)`），但 3.0.32 的
  `overworld/final_density` 直接引用 `tectonic:sloped_cheese`，全数据包没有
  任何地方引用 `tectonic:base_terrain`。因此按官方 3.0.32 数据复刻时，
  Terralith 依赖密度图的额外地形（如 `alpha_islands` 的岛）不会叠加；这是
  上游数据现状，不是加载失败。本复刻未擅自改 `final_density`。
- 两个自定义世界预设 `all_skylands` / `amplified_large_biomes` 的兼容层未专门验证。
- 依赖 `mod_api::__private::mod_index` 这一 commit 内可用的内部接口；Horizon
  升级 commit 后需重新检查并重编。
