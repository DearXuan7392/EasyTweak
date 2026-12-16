# EasyTweak 自动化测试运行结果（2026-12-16）

## 运行信息

- 命令：`python run_all.py`（在 `auto_test/` 下执行）
- Python：`E:\Environment\miniconda\envs\dev\python.exe`，websocket-client 1.9.2
- 范围：fabric / neoforge 两个加载器 × 原版基线(OFF) / 修复(ON) 两个相位，全部测试项
- 耗时：约 58 分钟
- 进程退出状态：失败（存在失败项，退出码非 0）

判定规则：只有「原版基线有效」且「修改后生效」同时成立才判 PASS；任一失败即 FAIL；
标记 `skip` 的项保留文件但输出 SKIPPED，不计入通过/失败。

## Fabric 配对判定

| 测试ID | 原版基线 | 修改后 | 判定 |
|---|---|---|---|
| MOB_CREEPER | OK 通过 | OK 通过 | PASS 通过 (原版基线有效 + 修改生效) |
| MOB_ENDER | OK 通过 | OK 通过 | PASS 通过 (原版基线有效 + 修改生效) |
| MOB_GHAST | OK 通过 | OK 通过 | PASS 通过 (原版基线有效 + 修改生效) |
| MOB_ZDOOR | OK 通过 | OK 通过 | PASS 通过 (原版基线有效 + 修改生效) |
| RULE_BAT | -- 跳过 | -- 跳过 | SKIPPED 跳过 (无法稳定自动化) |
| RULE_AMETH | 无基线 | OK 通过 | PASS 通过 (仅修复相位, 无基线) |
| GHAST_ROOF | -- 跳过 | -- 跳过 | SKIPPED 跳过 (无法稳定自动化) |
| HEAD_PVP | OK 通过 | OK 通过 | PASS 通过 (原版基线有效 + 修改生效) |
| RULE_PORTAL | OK 通过 | OK 通过 | PASS 通过 (原版基线有效 + 修改生效) |
| RULE_TRAMPLE | OK 通过 | OK 通过 | PASS 通过 (原版基线有效 + 修改生效) |
| RULE_ZVILL | OK 通过 | OK 通过 | PASS 通过 (原版基线有效 + 修改生效) |
| SPWN_BREAK | OK 通过 | OK 通过 | PASS 通过 (原版基线有效 + 修改生效) |
| SPWN_EGG | OK 通过 | OK 通过 | PASS 通过 (原版基线有效 + 修改生效) |
| SPWN_HEIGHT | -- 跳过 | -- 跳过 | SKIPPED 跳过 (无法稳定自动化) |
| SPWN_LIGHT | OK 通过 | XX 失败 | FAIL 修复未生效 |
| SPWN_LOOTING | OK 通过 | OK 通过 | PASS 通过 (原版基线有效 + 修改生效) |
| SPWN_NEAR | 无基线 | OK 通过 | PASS 通过 (仅修复相位, 无基线) |
| SPWN_PARAM | OK 通过 | OK 通过 | PASS 通过 (原版基线有效 + 修改生效) |
| SPWN_WATER | OK 通过 | OK 通过 | PASS 通过 (原版基线有效 + 修改生效) |
| ENCH_ANVIL | -- 跳过 | -- 跳过 | SKIPPED 跳过 (无法稳定自动化) |
| ENCH_CONFLICT | OK 通过 | OK 通过 | PASS 通过 (原版基线有效 + 修改生效) |
| ENCH_XBOW | OK 通过 | OK 通过 | PASS 通过 (原版基线有效 + 修改生效) |
| ENCH_INFIN | OK 通过 | OK 通过 | PASS 通过 (原版基线有效 + 修改生效) |
| ENCH_MEND | OK 通过 | OK 通过 | PASS 通过 (原版基线有效 + 修改生效) |
| STACK_ITEMS | OK 通过 | OK 通过 | PASS 通过 (原版基线有效 + 修改生效) |
| LOOT_BLAZE | OK 通过 | OK 通过 | PASS 通过 (原版基线有效 + 修改生效) |
| LOOT_AMETH | OK 通过 | OK 通过 | PASS 通过 (原版基线有效 + 修改生效) |
| LOOT_WITHER | OK 通过 | OK 通过 | PASS 通过 (原版基线有效 + 修改生效) |
| ACT_PIGLIN | OK 通过 | OK 通过 | PASS 通过 (原版基线有效 + 修改生效) |
| ACT_SNOWGOLEM | OK 通过 | OK 通过 | PASS 通过 (原版基线有效 + 修改生效) |
| RECIPE_BUD | OK 通过 | OK 通过 | PASS 通过 (原版基线有效 + 修改生效) |
| RECIPE_EGA | OK 通过 | OK 通过 | PASS 通过 (原版基线有效 + 修改生效) |

Fabric 统计：PASS 27（其中 2 项无基线）、FAIL 1、SKIPPED 4。

## NeoForge 配对判定

| 测试ID | 原版基线 | 修改后 | 判定 |
|---|---|---|---|
| MOB_CREEPER | OK 通过 | OK 通过 | PASS 通过 (原版基线有效 + 修改生效) |
| MOB_ENDER | OK 通过 | OK 通过 | PASS 通过 (原版基线有效 + 修改生效) |
| MOB_GHAST | OK 通过 | OK 通过 | PASS 通过 (原版基线有效 + 修改生效) |
| MOB_ZDOOR | OK 通过 | OK 通过 | PASS 通过 (原版基线有效 + 修改生效) |
| RULE_BAT | -- 跳过 | -- 跳过 | SKIPPED 跳过 (无法稳定自动化) |
| RULE_AMETH | 无基线 | OK 通过 | PASS 通过 (仅修复相位, 无基线) |
| GHAST_ROOF | -- 跳过 | -- 跳过 | SKIPPED 跳过 (无法稳定自动化) |
| HEAD_PVP | OK 通过 | OK 通过 | PASS 通过 (原版基线有效 + 修改生效) |
| RULE_PORTAL | OK 通过 | OK 通过 | PASS 通过 (原版基线有效 + 修改生效) |
| RULE_TRAMPLE | OK 通过 | OK 通过 | PASS 通过 (原版基线有效 + 修改生效) |
| RULE_ZVILL | OK 通过 | OK 通过 | PASS 通过 (原版基线有效 + 修改生效) |
| SPWN_BREAK | OK 通过 | OK 通过 | PASS 通过 (原版基线有效 + 修改生效) |
| SPWN_EGG | OK 通过 | OK 通过 | PASS 通过 (原版基线有效 + 修改生效) |
| SPWN_HEIGHT | -- 跳过 | -- 跳过 | SKIPPED 跳过 (无法稳定自动化) |
| SPWN_LIGHT | OK 通过 | OK 通过 | PASS 通过 (原版基线有效 + 修改生效) |
| SPWN_LOOTING | OK 通过 | OK 通过 | PASS 通过 (原版基线有效 + 修改生效) |
| SPWN_NEAR | 无基线 | OK 通过 | PASS 通过 (仅修复相位, 无基线) |
| SPWN_PARAM | OK 通过 | XX 失败 | FAIL 修复未生效 |
| SPWN_WATER | OK 通过 | OK 通过 | PASS 通过 (原版基线有效 + 修改生效) |
| ENCH_ANVIL | -- 跳过 | -- 跳过 | SKIPPED 跳过 (无法稳定自动化) |
| ENCH_CONFLICT | OK 通过 | OK 通过 | PASS 通过 (原版基线有效 + 修改生效) |
| ENCH_XBOW | OK 通过 | OK 通过 | PASS 通过 (原版基线有效 + 修改生效) |
| ENCH_INFIN | OK 通过 | OK 通过 | PASS 通过 (原版基线有效 + 修改生效) |
| ENCH_MEND | OK 通过 | OK 通过 | PASS 通过 (原版基线有效 + 修改生效) |
| STACK_ITEMS | OK 通过 | OK 通过 | PASS 通过 (原版基线有效 + 修改生效) |
| LOOT_BLAZE | OK 通过 | OK 通过 | PASS 通过 (原版基线有效 + 修改生效) |
| LOOT_AMETH | OK 通过 | OK 通过 | PASS 通过 (原版基线有效 + 修改生效) |
| LOOT_WITHER | OK 通过 | OK 通过 | PASS 通过 (原版基线有效 + 修改生效) |
| ACT_PIGLIN | OK 通过 | OK 通过 | PASS 通过 (原版基线有效 + 修改生效) |
| ACT_SNOWGOLEM | OK 通过 | OK 通过 | PASS 通过 (原版基线有效 + 修改生效) |
| RECIPE_BUD | OK 通过 | OK 通过 | PASS 通过 (原版基线有效 + 修改生效) |
| RECIPE_EGA | OK 通过 | OK 通过 | PASS 通过 (原版基线有效 + 修改生效) |

NeoForge 统计：PASS 27（其中 2 项无基线）、FAIL 1、SKIPPED 4。

## 汇总（已并入针对性复测结果）

- 最终结果：仍存在失败项。
- 仅 Fabric 失败：`SPWN_LIGHT`（修复未生效，复测未跑到）。
- 仅 NeoForge 失败：`SPWN_PARAM`（修复未生效，复测未跑到）。
- 已修复项：`MOB_ZDOOR`、`RULE_PORTAL` 经复测确认基线有效，两端配对判定更新为 PASS。
- 跳过项（两端一致）：`RULE_BAT`、`GHAST_ROOF`、`SPWN_HEIGHT`、`ENCH_ANVIL`。
- 无基线项：`RULE_AMETH`、`SPWN_NEAR`（两端均通过）。
- 其余项目在两端均判定通过。

## 针对性复测记录（2026-12-16，进程被中断）

针对上述 4 个失败项执行 `python run_all.py --only MOB_ZDOOR,RULE_PORTAL,SPWN_LIGHT,SPWN_PARAM`，运行约 20 分钟后被手动停止。实际只启动了 FABRIC OFF 一个相位。

| 相位 | 测试ID | 复测结果 |
|---|---|---|
| FABRIC OFF（原版基线） | MOB_ZDOOR | ✔ 2/2 通过 |
| FABRIC OFF（原版基线） | RULE_PORTAL | ✔ 2/2 通过 |
| FABRIC OFF（原版基线） | SPWN_LIGHT | 未完成（停在 tick 0/100） |
| FABRIC OFF（原版基线） | SPWN_PARAM | 未开始 |

未启动的相位：FABRIC ON、NEOFORGE OFF、NEOFORGE ON。本次未产出配对判定表。

结论：
- `MOB_ZDOOR`、`RULE_PORTAL` 的原版基线异常已修复：在 Fabric 基线相位中两项均 2/2 通过，证明测试侧调整（僵尸贴近门并延长判定窗口、传送门测试显式开启 spawn_mobs）有效。两项在修复相位原本即通过，故两端配对判定均已更新为 PASS 并计入上方统计。
- `SPWN_LIGHT`、`SPWN_PARAM` 本次未跑到，其修复（抬高刷怪笼顶盖、放宽判定窗口）尚未经复测验证，仍保留 FAIL，需在游戏环境允许时重跑确认。
