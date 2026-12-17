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

## Automated Mixin Injection Testing

`auto_test/` is a Python suite that verifies which mixins were injected at startup; design docs live in `auto_test/docs/00_Overview.md`.

- Because injection is decided once at startup from config, the suite no longer tests vanilla behavior (OFF baseline). Instead it checks that the applied-mixin set strictly matches the enabled features and that unenabled features injected nothing.
- `MixinConfigPlugin.shouldApplyMixin()` writes an `APPLY`/`SKIP` line per mixin to `config/easytweak.mixin-audit-<port>.log`, but only when the JVM system property `-Deasytweak.audit=true` is set. Both loaders' Gradle dev-run configs inject it (Fabric `vmArg`, NeoForge `systemProperty`); release builds never set it, so release behavior is unchanged. No marker file is used.
- `run_all.py` compares each client's audit log against the expected set defined in `CASES` (a few typical cases, not every feature): completeness (every declared mixin has a decision) plus exact APPLY-set equality. Expected mixins are relative to `com.dearxuan.easytweak.mixin.` and may differ per loader.
- Run from within `auto_test/`, not the repo root: `python run_all.py`. Each case × loader launches one client, waits for readiness, reads the audit log, then shuts down.
- Cases run in parallel (`--concurrency N` / `-j N`, default 4). Platform parallelism is on by default (each case launches Fabric + NeoForge together; `--no-platform-parallel` disables). Launches are serialized under a global lock (write config → clear port's old audit log → start → ready), since clients share the config file; audit logs are read concurrently by port. Ports are allocated per client. Default: 4 cases × 2 loaders = 8 clients.
- Scope flags: `--loader fabric|neoforge|all`, `--only <id,id>`, `--result <out.md>`. The old `test_*.py` gameplay specs are retained for reference but are no longer loaded.

## Config

Config is YAML via SnakeYAML, loaded once at startup — changes require a restart. The client GUI is a vanilla `Screen` in `common`; Fabric integrates ModMenu, NeoForge registers an `IConfigScreenFactory`.

## Branches & Remotes

One branch per mod + Minecraft version, named `v<modVersion>-mc<mcVersion>`; `master` is also kept. Work on the branch matching the target MC version. Remotes: `gitee` and `github`.
