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

- Run `python run_all.py` from within `auto_test/`, not the repo root. Both loaders are covered; scope flags narrow the run.
- Each test has an OFF vanilla-baseline phase and an ON fixed phase, and passes only when both hold. Config is read at startup, so each phase restarts the client. Tests are declarative `test_*.py` specs; the engine freezes the world and steps ticks to verify state.

## Config

Config is YAML via SnakeYAML, loaded once at startup — changes require a restart. The client GUI is a vanilla `Screen` in `common`; Fabric integrates ModMenu, NeoForge registers an `IConfigScreenFactory`.

## Branches & Remotes

One branch per mod + Minecraft version, named `v<modVersion>-mc<mcVersion>`; `master` is also kept. Work on the branch matching the target MC version. Remotes: `gitee` and `github`.
