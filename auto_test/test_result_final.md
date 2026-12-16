# EasyTweak 自动测试结果（2026-12-16 21:18:43）

- 范围参数: loader=all only='' cat='' file=''
- 端口映射: fabric=25599, neoforge=25600 (双端并行)
- 游戏参数: 主音量 0 / maxFps 10 / renderDistance 4 / Vulkan

```text
[select] 修复相位 32 项 / 基线相位 30 项 × 2 个加载器

================ FABRIC OFF 相位 (30 项, 端口 25599) ================

================ NEOFORGE OFF 相位 (30 项, 端口 25600) ================
[config] 已写入 E:\Jetbrains\project\IdeaProject\EasyTweak\fabric\runs\client\config\easytweak.yaml
[config] 已写入 E:\Jetbrains\project\IdeaProject\EasyTweak\neoforge\runs\client\config\easytweak.yaml
[game] 启动 gradlew :fabric:runClient (控制端口 25599) ...
[game] 启动 gradlew :neoforge:runClient (控制端口 25600) ...
[neoforge] grass_y=-61 base_y=-60
[fabric] grass_y=-61 base_y=-60
[32m✔ neoforge  MOB_CREEPER_OFF 4/4 通过[0m
[32m✔ neoforge  MOB_ENDER_OFF  2/2 通过[0m
[32m✔ neoforge  MOB_GHAST_OFF  4/4 通过[0m
[32m✔ neoforge  MOB_ZDOOR_OFF  2/2 通过[0m
[2m⊘ neoforge  RULE_BAT_OFF   跳过: 同 ON: 缺少可稳定复现的原版自然生成基线[0m
[2m⊘ neoforge  GHAST_ROOF_OFF 跳过: 恶魂 y>=128 自然生成概率极低, 短窗口 ON 断言恒真; /summon 绕过生成规则检查[0m
[32m✔ neoforge  HEAD_PVP_OFF   1/1 通过[0m
[32m✔ neoforge  RULE_PORTAL_OFF 2/2 通过[0m
[32m✔ neoforge  RULE_TRAMPLE_OFF 1/1 通过[0m
[32m✔ neoforge  RULE_ZVILL_OFF 3/3 通过[0m
[32m✔ neoforge  SPWN_BREAK_OFF 2/2 通过[0m
[32m✔ neoforge  SPWN_EGG_OFF   2/2 通过[0m
[2m⊘ neoforge  SPWN_HEIGHT_OFF 跳过: 同 ON: 缺少可稳定观测的生成高度基线[0m
[32m✔ neoforge  SPWN_LIGHT_OFF 1/1 通过[0m
[32m✔ neoforge  SPWN_LOOTING_OFF 1/1 通过[0m
[32m✔ neoforge  SPWN_PARAM_OFF 6/6 通过[0m
[32m✔ neoforge  SPWN_WATER_OFF 1/1 通过[0m
[2m⊘ neoforge  ENCH_ANVIL_OFF 跳过: 同 ON: 缺少可稳定构造的高花费铁砧基线[0m
[32m✔ neoforge  ENCH_CONFLICT_OFF 2/2 通过[0m
[32m✔ neoforge  ENCH_XBOW_OFF  1/1 通过[0m
[32m✔ neoforge  ENCH_INFIN_OFF 2/2 通过[0m
[32m✔ neoforge  ENCH_MEND_OFF  2/2 通过[0m
[32m✔ neoforge  STACK_ITEMS_OFF 3/3 通过[0m
[32m✔ neoforge  LOOT_BLAZE_OFF 1/1 通过[0m
[32m✔ neoforge  LOOT_AMETH_OFF 1/1 通过[0m
[32m✔ neoforge  LOOT_WITHER_OFF 1/1 通过[0m
[32m✔ neoforge  ACT_PIGLIN_OFF 3/3 通过[0m
[32m✔ neoforge  ACT_SNOWGOLEM_OFF 4/4 通过[0m
[32m✔ neoforge  RECIPE_BUD_OFF 1/1 通过[0m
[32m✔ neoforge  RECIPE_EGA_OFF 1/1 通过[0m
[game] neoforge 客户端已关闭
[32m✔ fabric    MOB_CREEPER_OFF 4/4 通过[0m
[32m✔ fabric    MOB_ENDER_OFF  2/2 通过[0m
[32m✔ fabric    MOB_GHAST_OFF  4/4 通过[0m
[32m✔ fabric    MOB_ZDOOR_OFF  2/2 通过[0m
[2m⊘ fabric    RULE_BAT_OFF   跳过: 同 ON: 缺少可稳定复现的原版自然生成基线[0m
[2m⊘ fabric    GHAST_ROOF_OFF 跳过: 恶魂 y>=128 自然生成概率极低, 短窗口 ON 断言恒真; /summon 绕过生成规则检查[0m
[32m✔ fabric    HEAD_PVP_OFF   1/1 通过[0m
[32m✔ fabric    RULE_PORTAL_OFF 2/2 通过[0m
[32m✔ fabric    RULE_TRAMPLE_OFF 1/1 通过[0m
[32m✔ fabric    RULE_ZVILL_OFF 3/3 通过[0m
[32m✔ fabric    SPWN_BREAK_OFF 2/2 通过[0m
[32m✔ fabric    SPWN_EGG_OFF   2/2 通过[0m
[2m⊘ fabric    SPWN_HEIGHT_OFF 跳过: 同 ON: 缺少可稳定观测的生成高度基线[0m
[32m✔ fabric    SPWN_LIGHT_OFF 1/1 通过[0m
[32m✔ fabric    SPWN_LOOTING_OFF 1/1 通过[0m
[32m✔ fabric    SPWN_PARAM_OFF 6/6 通过[0m
[32m✔ fabric    SPWN_WATER_OFF 1/1 通过[0m
[2m⊘ fabric    ENCH_ANVIL_OFF 跳过: 同 ON: 缺少可稳定构造的高花费铁砧基线[0m
[32m✔ fabric    ENCH_CONFLICT_OFF 2/2 通过[0m
[32m✔ fabric    ENCH_XBOW_OFF  1/1 通过[0m
[32m✔ fabric    ENCH_INFIN_OFF 2/2 通过[0m
[32m✔ fabric    ENCH_MEND_OFF  2/2 通过[0m
[32m✔ fabric    STACK_ITEMS_OFF 3/3 通过[0m
[32m✔ fabric    LOOT_BLAZE_OFF 1/1 通过[0m
[32m✔ fabric    LOOT_AMETH_OFF 1/1 通过[0m
[32m✔ fabric    LOOT_WITHER_OFF 1/1 通过[0m
[32m✔ fabric    ACT_PIGLIN_OFF 3/3 通过[0m
[32m✔ fabric    ACT_SNOWGOLEM_OFF 4/4 通过[0m
[32m✔ fabric    RECIPE_BUD_OFF 1/1 通过[0m
[32m✔ fabric    RECIPE_EGA_OFF 1/1 通过[0m
[game] fabric 客户端已关闭

================ FABRIC ON 相位 (32 项, 端口 25599) ================

================ NEOFORGE ON 相位 (32 项, 端口 25600) ================
[config] 已写入 E:\Jetbrains\project\IdeaProject\EasyTweak\neoforge\runs\client\config\easytweak.yaml
[config] 已写入 E:\Jetbrains\project\IdeaProject\EasyTweak\fabric\runs\client\config\easytweak.yaml
[game] 启动 gradlew :neoforge:runClient (控制端口 25600) ...
[game] 启动 gradlew :fabric:runClient (控制端口 25599) ...
[neoforge] grass_y=-61 base_y=-60
[fabric] grass_y=-61 base_y=-60
[32m✔ neoforge  MOB_CREEPER    5/5 通过[0m
[32m✔ neoforge  MOB_ENDER      2/2 通过[0m
[32m✔ neoforge  MOB_GHAST      5/5 通过[0m
[32m✔ neoforge  MOB_ZDOOR      2/2 通过[0m
[2m⊘ neoforge  RULE_BAT       跳过: 蝙蝠仅在地底天然洞穴自然生成, 超平坦世界无法稳定复现; /summon 绕过生成规则检查[0m
[32m✔ neoforge  RULE_AMETH     1/1 通过[0m
[2m⊘ neoforge  GHAST_ROOF     跳过: 恶魂 y>=128 自然生成概率极低, 短窗口 ON 断言恒真; /summon 绕过生成规则检查[0m
[32m✔ neoforge  HEAD_PVP       1/1 通过[0m
[32m✔ neoforge  RULE_PORTAL    2/2 通过[0m
[32m✔ neoforge  RULE_TRAMPLE   1/1 通过[0m
[32m✔ neoforge  RULE_ZVILL     3/3 通过[0m
[32m✔ neoforge  SPWN_BREAK     2/2 通过[0m
[32m✔ neoforge  SPWN_EGG       2/2 通过[0m
[2m⊘ neoforge  SPWN_HEIGHT    跳过: 生成高度被重力下落抹平, RPC 无法读取生成瞬间坐标, 无法稳定断言[0m
[32m✔ neoforge  SPWN_LIGHT     1/1 通过[0m
[32m✔ neoforge  SPWN_LOOTING   1/1 通过[0m
[32m✔ neoforge  SPWN_NEAR      4/4 通过[0m
[32m✔ neoforge  SPWN_PARAM     7/7 通过[0m
[32m✔ neoforge  SPWN_WATER     1/1 通过[0m
[2m⊘ neoforge  ENCH_ANVIL     跳过: MCTest 无读取 AnvilMenu.cost 的 RPC, 无法稳定构造花费 >39 的合成操作[0m
[32m✔ neoforge  ENCH_CONFLICT  2/2 通过[0m
[32m✔ neoforge  ENCH_XBOW      3/3 通过[0m
[32m✔ neoforge  ENCH_INFIN     4/4 通过[0m
[32m✔ neoforge  ENCH_MEND      2/2 通过[0m
[32m✔ neoforge  STACK_ITEMS    3/3 通过[0m
[32m✔ neoforge  LOOT_BLAZE     1/1 通过[0m
[32m✔ neoforge  LOOT_AMETH     1/1 通过[0m
[32m✔ neoforge  LOOT_WITHER    1/1 通过[0m
[32m✔ neoforge  ACT_PIGLIN     3/3 通过[0m
[32m✔ neoforge  ACT_SNOWGOLEM  4/4 通过[0m
[32m✔ neoforge  RECIPE_BUD     1/1 通过[0m
[32m✔ neoforge  RECIPE_EGA     1/1 通过[0m
[32m✔ fabric    MOB_CREEPER    5/5 通过[0m
[32m✔ fabric    MOB_ENDER      2/2 通过[0m
[32m✔ fabric    MOB_GHAST      5/5 通过[0m
[32m✔ fabric    MOB_ZDOOR      2/2 通过[0m
[2m⊘ fabric    RULE_BAT       跳过: 蝙蝠仅在地底天然洞穴自然生成, 超平坦世界无法稳定复现; /summon 绕过生成规则检查[0m
[32m✔ fabric    RULE_AMETH     1/1 通过[0m
[2m⊘ fabric    GHAST_ROOF     跳过: 恶魂 y>=128 自然生成概率极低, 短窗口 ON 断言恒真; /summon 绕过生成规则检查[0m
[32m✔ fabric    HEAD_PVP       1/1 通过[0m
[32m✔ fabric    RULE_PORTAL    2/2 通过[0m
[32m✔ fabric    RULE_TRAMPLE   1/1 通过[0m
[32m✔ fabric    RULE_ZVILL     3/3 通过[0m
[32m✔ fabric    SPWN_BREAK     2/2 通过[0m
[32m✔ fabric    SPWN_EGG       2/2 通过[0m
[2m⊘ fabric    SPWN_HEIGHT    跳过: 生成高度被重力下落抹平, RPC 无法读取生成瞬间坐标, 无法稳定断言[0m
[32m✔ fabric    SPWN_LIGHT     1/1 通过[0m
[32m✔ fabric    SPWN_LOOTING   1/1 通过[0m
[32m✔ fabric    SPWN_NEAR      4/4 通过[0m
[32m✔ fabric    SPWN_PARAM     7/7 通过[0m
[32m✔ fabric    SPWN_WATER     1/1 通过[0m
[2m⊘ fabric    ENCH_ANVIL     跳过: MCTest 无读取 AnvilMenu.cost 的 RPC, 无法稳定构造花费 >39 的合成操作[0m
[32m✔ fabric    ENCH_CONFLICT  2/2 通过[0m
[32m✔ fabric    ENCH_XBOW      3/3 通过[0m
[32m✔ fabric    ENCH_INFIN     4/4 通过[0m
[32m✔ fabric    ENCH_MEND      2/2 通过[0m
[32m✔ fabric    STACK_ITEMS    3/3 通过[0m
[32m✔ fabric    LOOT_BLAZE     1/1 通过[0m
[32m✔ fabric    LOOT_AMETH     1/1 通过[0m
[32m✔ fabric    LOOT_WITHER    1/1 通过[0m
[32m✔ fabric    ACT_PIGLIN     3/3 通过[0m
[32m✔ fabric    ACT_SNOWGOLEM  4/4 通过[0m
[32m✔ fabric    RECIPE_BUD     1/1 通过[0m
[32m✔ fabric    RECIPE_EGA     1/1 通过[0m
[game] neoforge 客户端已关闭
[game] fabric 客户端已关闭

================ fabric 配对判定 ================
测试ID            原版基线       修改后        判定
------------------------------------------------------------------------
MOB_CREEPER     OK 通过      OK 通过      PASS 通过 (原版基线有效 + 修改生效)
MOB_ENDER       OK 通过      OK 通过      PASS 通过 (原版基线有效 + 修改生效)
MOB_GHAST       OK 通过      OK 通过      PASS 通过 (原版基线有效 + 修改生效)
MOB_ZDOOR       OK 通过      OK 通过      PASS 通过 (原版基线有效 + 修改生效)
RULE_BAT        -- 跳过      -- 跳过      SKIPPED 跳过 (无法稳定自动化)
RULE_AMETH      无基线        OK 通过      PASS 通过 (仅修复相位, 无基线)
GHAST_ROOF      -- 跳过      -- 跳过      SKIPPED 跳过 (无法稳定自动化)
HEAD_PVP        OK 通过      OK 通过      PASS 通过 (原版基线有效 + 修改生效)
RULE_PORTAL     OK 通过      OK 通过      PASS 通过 (原版基线有效 + 修改生效)
RULE_TRAMPLE    OK 通过      OK 通过      PASS 通过 (原版基线有效 + 修改生效)
RULE_ZVILL      OK 通过      OK 通过      PASS 通过 (原版基线有效 + 修改生效)
SPWN_BREAK      OK 通过      OK 通过      PASS 通过 (原版基线有效 + 修改生效)
SPWN_EGG        OK 通过      OK 通过      PASS 通过 (原版基线有效 + 修改生效)
SPWN_HEIGHT     -- 跳过      -- 跳过      SKIPPED 跳过 (无法稳定自动化)
SPWN_LIGHT      OK 通过      OK 通过      PASS 通过 (原版基线有效 + 修改生效)
SPWN_LOOTING    OK 通过      OK 通过      PASS 通过 (原版基线有效 + 修改生效)
SPWN_NEAR       无基线        OK 通过      PASS 通过 (仅修复相位, 无基线)
SPWN_PARAM      OK 通过      OK 通过      PASS 通过 (原版基线有效 + 修改生效)
SPWN_WATER      OK 通过      OK 通过      PASS 通过 (原版基线有效 + 修改生效)
ENCH_ANVIL      -- 跳过      -- 跳过      SKIPPED 跳过 (无法稳定自动化)
ENCH_CONFLICT   OK 通过      OK 通过      PASS 通过 (原版基线有效 + 修改生效)
ENCH_XBOW       OK 通过      OK 通过      PASS 通过 (原版基线有效 + 修改生效)
ENCH_INFIN      OK 通过      OK 通过      PASS 通过 (原版基线有效 + 修改生效)
ENCH_MEND       OK 通过      OK 通过      PASS 通过 (原版基线有效 + 修改生效)
STACK_ITEMS     OK 通过      OK 通过      PASS 通过 (原版基线有效 + 修改生效)
LOOT_BLAZE      OK 通过      OK 通过      PASS 通过 (原版基线有效 + 修改生效)
LOOT_AMETH      OK 通过      OK 通过      PASS 通过 (原版基线有效 + 修改生效)
LOOT_WITHER     OK 通过      OK 通过      PASS 通过 (原版基线有效 + 修改生效)
ACT_PIGLIN      OK 通过      OK 通过      PASS 通过 (原版基线有效 + 修改生效)
ACT_SNOWGOLEM   OK 通过      OK 通过      PASS 通过 (原版基线有效 + 修改生效)
RECIPE_BUD      OK 通过      OK 通过      PASS 通过 (原版基线有效 + 修改生效)
RECIPE_EGA      OK 通过      OK 通过      PASS 通过 (原版基线有效 + 修改生效)
------------------------------------------------------------------------

================ neoforge 配对判定 ================
测试ID            原版基线       修改后        判定
------------------------------------------------------------------------
MOB_CREEPER     OK 通过      OK 通过      PASS 通过 (原版基线有效 + 修改生效)
MOB_ENDER       OK 通过      OK 通过      PASS 通过 (原版基线有效 + 修改生效)
MOB_GHAST       OK 通过      OK 通过      PASS 通过 (原版基线有效 + 修改生效)
MOB_ZDOOR       OK 通过      OK 通过      PASS 通过 (原版基线有效 + 修改生效)
RULE_BAT        -- 跳过      -- 跳过      SKIPPED 跳过 (无法稳定自动化)
RULE_AMETH      无基线        OK 通过      PASS 通过 (仅修复相位, 无基线)
GHAST_ROOF      -- 跳过      -- 跳过      SKIPPED 跳过 (无法稳定自动化)
HEAD_PVP        OK 通过      OK 通过      PASS 通过 (原版基线有效 + 修改生效)
RULE_PORTAL     OK 通过      OK 通过      PASS 通过 (原版基线有效 + 修改生效)
RULE_TRAMPLE    OK 通过      OK 通过      PASS 通过 (原版基线有效 + 修改生效)
RULE_ZVILL      OK 通过      OK 通过      PASS 通过 (原版基线有效 + 修改生效)
SPWN_BREAK      OK 通过      OK 通过      PASS 通过 (原版基线有效 + 修改生效)
SPWN_EGG        OK 通过      OK 通过      PASS 通过 (原版基线有效 + 修改生效)
SPWN_HEIGHT     -- 跳过      -- 跳过      SKIPPED 跳过 (无法稳定自动化)
SPWN_LIGHT      OK 通过      OK 通过      PASS 通过 (原版基线有效 + 修改生效)
SPWN_LOOTING    OK 通过      OK 通过      PASS 通过 (原版基线有效 + 修改生效)
SPWN_NEAR       无基线        OK 通过      PASS 通过 (仅修复相位, 无基线)
SPWN_PARAM      OK 通过      OK 通过      PASS 通过 (原版基线有效 + 修改生效)
SPWN_WATER      OK 通过      OK 通过      PASS 通过 (原版基线有效 + 修改生效)
ENCH_ANVIL      -- 跳过      -- 跳过      SKIPPED 跳过 (无法稳定自动化)
ENCH_CONFLICT   OK 通过      OK 通过      PASS 通过 (原版基线有效 + 修改生效)
ENCH_XBOW       OK 通过      OK 通过      PASS 通过 (原版基线有效 + 修改生效)
ENCH_INFIN      OK 通过      OK 通过      PASS 通过 (原版基线有效 + 修改生效)
ENCH_MEND       OK 通过      OK 通过      PASS 通过 (原版基线有效 + 修改生效)
STACK_ITEMS     OK 通过      OK 通过      PASS 通过 (原版基线有效 + 修改生效)
LOOT_BLAZE      OK 通过      OK 通过      PASS 通过 (原版基线有效 + 修改生效)
LOOT_AMETH      OK 通过      OK 通过      PASS 通过 (原版基线有效 + 修改生效)
LOOT_WITHER     OK 通过      OK 通过      PASS 通过 (原版基线有效 + 修改生效)
ACT_PIGLIN      OK 通过      OK 通过      PASS 通过 (原版基线有效 + 修改生效)
ACT_SNOWGOLEM   OK 通过      OK 通过      PASS 通过 (原版基线有效 + 修改生效)
RECIPE_BUD      OK 通过      OK 通过      PASS 通过 (原版基线有效 + 修改生效)
RECIPE_EGA      OK 通过      OK 通过      PASS 通过 (原版基线有效 + 修改生效)
------------------------------------------------------------------------
[config] 已恢复默认配置文件 (全部关闭, 下次启动生效)

========================================================================
全部配对判定通过。
```

- 耗时: 32.7 分钟
- 退出码: 0
