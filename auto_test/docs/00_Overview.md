# EasyTweak 自动化测试说明（Mixin 注入审计）

## 测试目标

EasyTweak 已改为**启动期动态注入**：配置只在启动时读取一次，未开启的功能其 mixin 根本不会注入。
因此不再需要「原版基线（OFF）」行为测试——未开启时原版行为天然成立，无需在游戏里验证。
测试改为直接校验**注入决策本身**：

> 三个 `easytweak*.mixins.json` 声明的每个 mixin 都必须有且仅有一条 `APPLY`/`SKIP` 决策，
> 且 `APPLY` 集合必须与「配置开启的功能对应的 mixin 集合」严格相等——既不遗漏，也不多注入。

## 工作原理

- `MixinConfigPlugin.shouldApplyMixin()` 是每个 mixin 注入前的唯一决策点，调用 `LaunchConfig.shouldApplyMixin()`。
- 仅当 JVM 带 `-Deasytweak.audit=true` 系统属性时，该插件才把每次决策以
  `APPLY <完整类名>` / `SKIP <完整类名>` 追加到 `config/easytweak.mixin-audit-<MCTEST_PORT>.log`。
  - 该属性由两个 loader 的 Gradle dev-run 配置注入（Fabric `vmArg`、NeoForge `systemProperty`），
    不写入任何文件，也不进入发布产物。
  - **release 状态完全不受影响**：正常游玩的启动环境没有该属性，插件不产生任何输出，行为与改动前一致。
- `run_all.py` 按端口读取各客户端的审计日志，与期望集合比对：
  1. **完整性**：该加载器 `mixins.json`（common + 加载器专属）声明的每个 mixin 都要有决策记录；
  2. **严格匹配**：实际 `APPLY` 集合 == 案例期望集合。

## 典型案例

只选少数典型案例，不逐个功能开启验证（`run_all.py` 的 `CASES`）：

| 案例 ID | 配置 | 期望 |
|---|---|---|
| `MX_OFF` | 全部默认关闭 | 不注入任何 mixin |
| `MX_RULES` | 开启禁止蝙蝠 + 禁止踩踏 | 仅注入这两个功能各自的 mixin |
| `MX_REAL_INFINITY` | 仅开启无限附魔（单配置映射多个包） | 功能 mixin + 共用的 `registry.patches` 补丁均注入 |
| `MX_STACKABLE` | 三项堆叠数值偏离默认 | 仅注入对应三项 mixin |
| `MX_LIGHT_RESTRICTION` | 开启取消光照限制 | Fabric 与 NeoForge 各自只注入自己那组 mixin（加载器差异） |

期望 mixin 用相对 `com.dearxuan.easytweak.mixin.` 的类名书写；按加载器不同的案例用 `{fabric: [...], neoforge: [...]}`。

## 运行方式

在 `auto_test/` 下执行（需已安装 websocket-client 的 Python 环境）：

```
python run_all.py                              # 全部案例 × 双平台
python run_all.py --concurrency 2              # 配置并发数改为 2 (默认 4)
python run_all.py --no-platform-parallel       # 关闭平台并发: fabric/neoforge 顺序运行
python run_all.py --loader fabric              # 只跑 fabric
python run_all.py --only MX_OFF,MX_RULES       # 只跑指定案例
python run_all.py --result out.md              # 指定结果文件
```

并发与结果落盘：

- 两级并发：`--concurrency`（默认 4，同时最多 N 个案例）+ 平台并发（默认开启，每案例同时跑
  Fabric 与 NeoForge）。两者叠加时最多 8 个客户端。
- 启动严格串行：「写配置 → 清理该端口旧审计日志 → 启动 → 等就绪」由全局锁保护，因为同平台客户端
  共享配置文件；就绪后各客户端配置已冻结，并发读取各自端口的审计日志。
- 端口按平台分段动态分配（fabric 25700、neoforge 25800 起，步长 2），MCTest 读 `MCTEST_PORT`；
  该变量同时用于区分审计日志文件名，避免并发互相覆盖。
- 启动前写两端 `options.txt`（Vulkan 后端 / 主音量 0 / maxFps 10 / renderDistance 4）降低多开占用。
- 每次运行把完整输出写到 `auto_test/test_result_<时间戳>.md`（可用 `--result` 覆盖），判定表逐案例列出
  两个加载器的 PASS/FAIL；失败时打印缺失/多余的具体 mixin 列表。

## 判定语义

- 客户端启动到就绪即视为审计数据完整（mixin 决策发生在 Mixin 初始化早期，远早于游戏就绪）。
- 某案例某加载器通过 = 审计日志存在 + 声明集合全覆盖 + APPLY 集合与期望完全一致。
- 全部案例全部加载器通过时脚本退出码 0，否则 1。

## 关于旧的功能测试文件

各分类目录下的 `test_*.py`（含 `SPEC_ON` / `SPEC_OFF`）、`specs.py`、`helpers.py` 属于旧的
「游戏行为验证 + 原版基线」范式，**已不再被 `run_all.py` 加载**。保留仅作历史参考，不参与运行与判定。
新范式无需它们在游戏里构造场景，只需验证启动期的注入决策。
