## Project

EasyTweak is a Minecraft mod providing optional vanilla tweaks, all off by default and enabled through config. Only the server needs it installed. One mod supports both Fabric and NeoForge. MIT license.

`FEATURES.md` is the mod feature specification — keep it in sync with code changes.

## Architecture

Gradle multi-project, multi-loader layout:

- `common/` — loader-independent logic, Mixins and shared resources, compiled against NeoForm.
- `fabric/` / `neoforge/` — thin entrypoints and platform adapters.

Loader modules compile `common` sources directly via the convention plugins in `buildSrc/`. Platform differences are resolved at runtime through the `IPlatformHelper` / `Services` abstraction in `common`. Keep gameplay logic in `common`; touch loader modules only for platform integration. All modules use Mojang official mappings.

## Build

- Always use the Gradle wrapper. All versions live in `gradle.properties`; any new property must also be added to the `expandProps` map in `easytweak-common.gradle` for resource expansion.
- `gradlew build` produces per-loader and universal jars under `target/`. Dev runs are `:<loader>:runClient` / `runServer` with per-module `runs/` directories. These runs set `-XX:StackShadowPages=32` in Gradle to prevent native crashes — already configured, no extra action needed.

## Automated In-Game Testing

`auto_test/` is a Python suite driving the dev client through the MCTest websocket API; design docs live in `auto_test/docs/`.

- Run from within `auto_test/`, not the repo root: `python run_all.py`. Tests are declarative `test_*.py` specs; the engine freezes the world and steps ticks to verify state.
- Config is read once at startup, so tests are grouped by the config each needs: each feature test enables only its own option; all vanilla-baseline (OFF) specs share one all-off group. Each group launches clients once and runs its specs together. A group passes only when both its OFF baseline and ON check hold.
- Config groups run in parallel (`--concurrency N` / `-j N`, default 4). Platform parallelism is on by default (each group launches Fabric + NeoForge together; `--no-platform-parallel` disables). Launches are serialized under a global lock (write config → start → ready), since clients share the config file; tests then run concurrently. Ports are allocated per client to avoid conflicts. Default: 4 configs × 2 loaders = 8 clients.
- Scope flags: `--loader fabric|neoforge|all`, `--only <id,id>`, `--cat <name,name>`, `--file <path>`, `--result <out.md>`.

## Config

Config is YAML via SnakeYAML, loaded once at startup — changes require a restart. The client GUI is a vanilla `Screen` in `common`; Fabric integrates ModMenu, NeoForge registers an `IConfigScreenFactory`.

## Branches & Remotes

One branch per mod + Minecraft version, named `v<modVersion>-mc<mcVersion>`; `master` is also kept. Work on the branch matching the target MC version. Remotes: `gitee` and `github`.
