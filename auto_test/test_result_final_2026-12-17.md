# EasyTweak 自动测试结果（2026-12-17 12:59:54）

- 范围参数: loader=all only='' cat='' file=''
- 并发: 配置并发=4, 平台并发=True
- 端口分配: fabric 从 25700 起, neoforge 从 25800 起 (步长 2, 每实例唯一)
- 游戏参数: 主音量 0 / maxFps 10 / renderDistance 4 / Vulkan

```text
[select] 修复相位 32 项 / 基线相位 30 项 × 2 个加载器, 分为 33 个配置组
[concurrency] 配置并发=4, 平台并发=开
[config] 已写入 E:\Jetbrains\project\IdeaProject\EasyTweak\fabric\runs\client\config\easytweak.yaml  (g3_fabric_MobGriefing_Disable_Ghast_Griefing)
[game] 启动 gradlew :fabric:runClient (端口 25700, 日志 auto_test_g3_fabric_MobGriefing_Disable_Ghast_Griefing.log) ...
[config] 已写入 E:\Jetbrains\project\IdeaProject\EasyTweak\neoforge\runs\client\config\easytweak.yaml  (g3_neoforge_MobGriefing_Disable_Ghast_Griefing)
[game] 启动 gradlew :neoforge:runClient (端口 25800, 日志 auto_test_g3_neoforge_MobGriefing_Disable_Ghast_Griefing.log) ...
[g3_fabric_MobGriefing_Disable_Ghast_Griefing] grass_y=-61 base_y=-60
[config] 已写入 E:\Jetbrains\project\IdeaProject\EasyTweak\fabric\runs\client\config\easytweak.yaml  (g1_fabric_MobGriefing_Disable_Creeper_Griefing)
[game] 启动 gradlew :fabric:runClient (端口 25702, 日志 auto_test_g1_fabric_MobGriefing_Disable_Creeper_Griefing.log) ...
[g3_neoforge_MobGriefing_Disable_Ghast_Griefing] grass_y=-61 base_y=-60
[32m✔ fabric    MOB_GHAST      5/5 通过[0m
[config] 已写入 E:\Jetbrains\project\IdeaProject\EasyTweak\neoforge\runs\client\config\easytweak.yaml  (g1_neoforge_MobGriefing_Disable_Creeper_Griefing)
[game] 启动 gradlew :neoforge:runClient (端口 25802, 日志 auto_test_g1_neoforge_MobGriefing_Disable_Creeper_Griefing.log) ...
[game] fabric 客户端已关闭 (端口 25700)
[g1_fabric_MobGriefing_Disable_Creeper_Griefing] grass_y=-61 base_y=-60
[32m✔ neoforge  MOB_GHAST      5/5 通过[0m
[config] 已写入 E:\Jetbrains\project\IdeaProject\EasyTweak\fabric\runs\client\config\easytweak.yaml  (off_fabric)
[game] 启动 gradlew :fabric:runClient (端口 25704, 日志 auto_test_off_fabric.log) ...
[game] neoforge 客户端已关闭 (端口 25800)
[g1_neoforge_MobGriefing_Disable_Creeper_Griefing] grass_y=-61 base_y=-60
[32m✔ fabric    MOB_CREEPER    5/5 通过[0m
[config] 已写入 E:\Jetbrains\project\IdeaProject\EasyTweak\neoforge\runs\client\config\easytweak.yaml  (off_neoforge)
[game] 启动 gradlew :neoforge:runClient (端口 25804, 日志 auto_test_off_neoforge.log) ...
[game] fabric 客户端已关闭 (端口 25702)
[off_fabric] grass_y=-61 base_y=-60
[32m✔ neoforge  MOB_CREEPER    5/5 通过[0m
[config] 已写入 E:\Jetbrains\project\IdeaProject\EasyTweak\fabric\runs\client\config\easytweak.yaml  (g2_fabric_MobGriefing_Disable_Enderman_Pick_Up)
[game] 启动 gradlew :fabric:runClient (端口 25706, 日志 auto_test_g2_fabric_MobGriefing_Disable_Enderman_Pick_Up.log) ...
[game] neoforge 客户端已关闭 (端口 25802)
[off_neoforge] grass_y=-61 base_y=-60
[config] 已写入 E:\Jetbrains\project\IdeaProject\EasyTweak\neoforge\runs\client\config\easytweak.yaml  (g2_neoforge_MobGriefing_Disable_Enderman_Pick_Up)
[game] 启动 gradlew :neoforge:runClient (端口 25806, 日志 auto_test_g2_neoforge_MobGriefing_Disable_Enderman_Pick_Up.log) ...
[g2_fabric_MobGriefing_Disable_Enderman_Pick_Up] grass_y=-61 base_y=-60
[config] 已写入 E:\Jetbrains\project\IdeaProject\EasyTweak\fabric\runs\client\config\easytweak.yaml  (g4_fabric_MobGriefing_Disable_Zombie_Break_Door)
[game] 启动 gradlew :fabric:runClient (端口 25708, 日志 auto_test_g4_fabric_MobGriefing_Disable_Zombie_Break_Door.log) ...
[g2_neoforge_MobGriefing_Disable_Enderman_Pick_Up] grass_y=-61 base_y=-60
[config] 已写入 E:\Jetbrains\project\IdeaProject\EasyTweak\neoforge\runs\client\config\easytweak.yaml  (g4_neoforge_MobGriefing_Disable_Zombie_Break_Door)
[game] 启动 gradlew :neoforge:runClient (端口 25808, 日志 auto_test_g4_neoforge_MobGriefing_Disable_Zombie_Break_Door.log) ...
[g4_fabric_MobGriefing_Disable_Zombie_Break_Door] grass_y=-61 base_y=-60
[config] 已写入 E:\Jetbrains\project\IdeaProject\EasyTweak\fabric\runs\client\config\easytweak.yaml  (g5_fabric_GameRule_Disable_Bat_Spawning)
[game] 启动 gradlew :fabric:runClient (端口 25710, 日志 auto_test_g5_fabric_GameRule_Disable_Bat_Spawning.log) ...
[g4_neoforge_MobGriefing_Disable_Zombie_Break_Door] grass_y=-61 base_y=-60
[config] 已写入 E:\Jetbrains\project\IdeaProject\EasyTweak\neoforge\runs\client\config\easytweak.yaml  (g5_neoforge_GameRule_Disable_Bat_Spawning)
[game] 启动 gradlew :neoforge:runClient (端口 25810, 日志 auto_test_g5_neoforge_GameRule_Disable_Bat_Spawning.log) ...
[g5_fabric_GameRule_Disable_Bat_Spawning] grass_y=-61 base_y=-60
[2m⊘ fabric    RULE_BAT       跳过: 蝙蝠仅在地底天然洞穴自然生成, 超平坦世界无法稳定复现; /summon 绕过生成规则检查[0m
[game] fabric 客户端已关闭 (端口 25710)
[g5_neoforge_GameRule_Disable_Bat_Spawning] grass_y=-61 base_y=-60
[2m⊘ neoforge  RULE_BAT       跳过: 蝙蝠仅在地底天然洞穴自然生成, 超平坦世界无法稳定复现; /summon 绕过生成规则检查[0m
[game] neoforge 客户端已关闭 (端口 25810)
[config] 已写入 E:\Jetbrains\project\IdeaProject\EasyTweak\fabric\runs\client\config\easytweak.yaml  (g6_fabric_GameRule_Fast_Budding_Amethyst)
[game] 启动 gradlew :fabric:runClient (端口 25712, 日志 auto_test_g6_fabric_GameRule_Fast_Budding_Amethyst.log) ...
[32m✔ fabric    MOB_ENDER      2/2 通过[0m
[game] fabric 客户端已关闭 (端口 25706)
[32m✔ fabric    MOB_ZDOOR      2/2 通过[0m
[config] 已写入 E:\Jetbrains\project\IdeaProject\EasyTweak\neoforge\runs\client\config\easytweak.yaml  (g6_neoforge_GameRule_Fast_Budding_Amethyst)
[game] 启动 gradlew :neoforge:runClient (端口 25812, 日志 auto_test_g6_neoforge_GameRule_Fast_Budding_Amethyst.log) ...
[game] fabric 客户端已关闭 (端口 25708)
[g6_fabric_GameRule_Fast_Budding_Amethyst] grass_y=-61 base_y=-60
[32m✔ neoforge  MOB_ENDER      2/2 通过[0m
[32m✔ neoforge  MOB_ZDOOR      2/2 通过[0m
[game] neoforge 客户端已关闭 (端口 25806)
[game] neoforge 客户端已关闭 (端口 25808)
[config] 已写入 E:\Jetbrains\project\IdeaProject\EasyTweak\fabric\runs\client\config\easytweak.yaml  (g7_fabric_GameRule_Disable_Ghast_Spawning_Above_Bedrock)
[game] 启动 gradlew :fabric:runClient (端口 25714, 日志 auto_test_g7_fabric_GameRule_Disable_Ghast_Spawning_Above_Bedrock.log) ...
[g6_neoforge_GameRule_Fast_Budding_Amethyst] grass_y=-61 base_y=-60
[32m✔ fabric    RULE_AMETH     1/1 通过[0m
[game] fabric 客户端已关闭 (端口 25712)
[config] 已写入 E:\Jetbrains\project\IdeaProject\EasyTweak\neoforge\runs\client\config\easytweak.yaml  (g7_neoforge_GameRule_Disable_Ghast_Spawning_Above_Bedrock)
[game] 启动 gradlew :neoforge:runClient (端口 25814, 日志 auto_test_g7_neoforge_GameRule_Disable_Ghast_Spawning_Above_Bedrock.log) ...
[g7_fabric_GameRule_Disable_Ghast_Spawning_Above_Bedrock] grass_y=-61 base_y=-60
[2m⊘ fabric    GHAST_ROOF     跳过: 恶魂 y>=128 自然生成概率极低, 短窗口 ON 断言恒真; /summon 绕过生成规则检查[0m
[32m✔ neoforge  RULE_AMETH     1/1 通过[0m
[game] fabric 客户端已关闭 (端口 25714)
[game] neoforge 客户端已关闭 (端口 25812)
[config] 已写入 E:\Jetbrains\project\IdeaProject\EasyTweak\fabric\runs\client\config\easytweak.yaml  (g8_fabric_GameRule_Drop_Player_Head)
[game] 启动 gradlew :fabric:runClient (端口 25716, 日志 auto_test_g8_fabric_GameRule_Drop_Player_Head.log) ...
[g7_neoforge_GameRule_Disable_Ghast_Spawning_Above_Bedrock] grass_y=-61 base_y=-60
[2m⊘ neoforge  GHAST_ROOF     跳过: 恶魂 y>=128 自然生成概率极低, 短窗口 ON 断言恒真; /summon 绕过生成规则检查[0m
[game] neoforge 客户端已关闭 (端口 25814)
[config] 已写入 E:\Jetbrains\project\IdeaProject\EasyTweak\neoforge\runs\client\config\easytweak.yaml  (g8_neoforge_GameRule_Drop_Player_Head)
[game] 启动 gradlew :neoforge:runClient (端口 25816, 日志 auto_test_g8_neoforge_GameRule_Drop_Player_Head.log) ...
[g8_fabric_GameRule_Drop_Player_Head] grass_y=-61 base_y=-60
[32m✔ fabric    HEAD_PVP       1/1 通过[0m
[game] fabric 客户端已关闭 (端口 25716)
[config] 已写入 E:\Jetbrains\project\IdeaProject\EasyTweak\fabric\runs\client\config\easytweak.yaml  (g9_fabric_GameRule_Disable_Nether_Portal_Spawning_Zombified_Piglin)
[game] 启动 gradlew :fabric:runClient (端口 25718, 日志 auto_test_g9_fabric_GameRule_Disable_Nether_Portal_Spawning_Zombified_Piglin.log) ...
[g8_neoforge_GameRule_Drop_Player_Head] grass_y=-61 base_y=-60
[32m✔ neoforge  HEAD_PVP       1/1 通过[0m
[game] neoforge 客户端已关闭 (端口 25816)
[config] 已写入 E:\Jetbrains\project\IdeaProject\EasyTweak\neoforge\runs\client\config\easytweak.yaml  (g9_neoforge_GameRule_Disable_Nether_Portal_Spawning_Zombified_Piglin)
[game] 启动 gradlew :neoforge:runClient (端口 25818, 日志 auto_test_g9_neoforge_GameRule_Disable_Nether_Portal_Spawning_Zombified_Piglin.log) ...
[g9_fabric_GameRule_Disable_Nether_Portal_Spawning_Zombified_Piglin] grass_y=-61 base_y=-60
[config] 已写入 E:\Jetbrains\project\IdeaProject\EasyTweak\fabric\runs\client\config\easytweak.yaml  (g10_fabric_GameRule_Disable_Trample)
[game] 启动 gradlew :fabric:runClient (端口 25720, 日志 auto_test_g10_fabric_GameRule_Disable_Trample.log) ...
[g9_neoforge_GameRule_Disable_Nether_Portal_Spawning_Zombified_Piglin] grass_y=-61 base_y=-60
[32m✔ fabric    RULE_PORTAL    2/2 通过[0m
[game] fabric 客户端已关闭 (端口 25718)
[config] 已写入 E:\Jetbrains\project\IdeaProject\EasyTweak\neoforge\runs\client\config\easytweak.yaml  (g10_neoforge_GameRule_Disable_Trample)
[game] 启动 gradlew :neoforge:runClient (端口 25820, 日志 auto_test_g10_neoforge_GameRule_Disable_Trample.log) ...
[g10_fabric_GameRule_Disable_Trample] grass_y=-61 base_y=-60
[32m✔ fabric    RULE_TRAMPLE   1/1 通过[0m
[32m✔ neoforge  RULE_PORTAL    2/2 通过[0m
[game] fabric 客户端已关闭 (端口 25720)
[config] 已写入 E:\Jetbrains\project\IdeaProject\EasyTweak\fabric\runs\client\config\easytweak.yaml  (g11_fabric_GameRule_Superb_Medical_Skill)
[game] 启动 gradlew :fabric:runClient (端口 25722, 日志 auto_test_g11_fabric_GameRule_Superb_Medical_Skill.log) ...
[game] neoforge 客户端已关闭 (端口 25818)
[g10_neoforge_GameRule_Disable_Trample] grass_y=-61 base_y=-60
[32m✔ neoforge  RULE_TRAMPLE   1/1 通过[0m
[config] 已写入 E:\Jetbrains\project\IdeaProject\EasyTweak\neoforge\runs\client\config\easytweak.yaml  (g11_neoforge_GameRule_Superb_Medical_Skill)
[game] 启动 gradlew :neoforge:runClient (端口 25822, 日志 auto_test_g11_neoforge_GameRule_Superb_Medical_Skill.log) ...
[game] neoforge 客户端已关闭 (端口 25820)
[g11_fabric_GameRule_Superb_Medical_Skill] grass_y=-61 base_y=-60
[config] 已写入 E:\Jetbrains\project\IdeaProject\EasyTweak\fabric\runs\client\config\easytweak.yaml  (g12_fabric_BetterSpawner_Drop_Spawner_Itself__BetterSpawner_No_Experien)
[game] 启动 gradlew :fabric:runClient (端口 25724, 日志 auto_test_g12_fabric_BetterSpawner_Drop_Spawner_Itself__BetterSpawner_No_Experien.log) ...
[g11_neoforge_GameRule_Superb_Medical_Skill] grass_y=-61 base_y=-60
[32m✔ fabric    RULE_ZVILL     3/3 通过[0m
[game] fabric 客户端已关闭 (端口 25722)
[config] 已写入 E:\Jetbrains\project\IdeaProject\EasyTweak\neoforge\runs\client\config\easytweak.yaml  (g12_neoforge_BetterSpawner_Drop_Spawner_Itself__BetterSpawner_No_Experien)
[game] 启动 gradlew :neoforge:runClient (端口 25824, 日志 auto_test_g12_neoforge_BetterSpawner_Drop_Spawner_Itself__BetterSpawner_No_Experien.log) ...
[g12_fabric_BetterSpawner_Drop_Spawner_Itself__BetterSpawner_No_Experien] grass_y=-61 base_y=-60
[32m✔ neoforge  RULE_ZVILL     3/3 通过[0m
[game] neoforge 客户端已关闭 (端口 25822)
[32m✔ fabric    SPWN_BREAK     2/2 通过[0m
[game] fabric 客户端已关闭 (端口 25724)
[config] 已写入 E:\Jetbrains\project\IdeaProject\EasyTweak\fabric\runs\client\config\easytweak.yaml  (g13_fabric_BetterSpawner_Egg_Swap_Drop_Original)
[game] 启动 gradlew :fabric:runClient (端口 25726, 日志 auto_test_g13_fabric_BetterSpawner_Egg_Swap_Drop_Original.log) ...
[g12_neoforge_BetterSpawner_Drop_Spawner_Itself__BetterSpawner_No_Experien] grass_y=-61 base_y=-60
[32m✔ neoforge  SPWN_BREAK     2/2 通过[0m
[config] 已写入 E:\Jetbrains\project\IdeaProject\EasyTweak\neoforge\runs\client\config\easytweak.yaml  (g13_neoforge_BetterSpawner_Egg_Swap_Drop_Original)
[game] 启动 gradlew :neoforge:runClient (端口 25826, 日志 auto_test_g13_neoforge_BetterSpawner_Egg_Swap_Drop_Original.log) ...
[game] neoforge 客户端已关闭 (端口 25824)
[g13_fabric_BetterSpawner_Egg_Swap_Drop_Original] grass_y=-61 base_y=-60
[32m✔ fabric    SPWN_EGG       2/2 通过[0m
[game] fabric 客户端已关闭 (端口 25726)
[config] 已写入 E:\Jetbrains\project\IdeaProject\EasyTweak\fabric\runs\client\config\easytweak.yaml  (g14_fabric_BetterSpawner_Spawner_Height)
[game] 启动 gradlew :fabric:runClient (端口 25728, 日志 auto_test_g14_fabric_BetterSpawner_Spawner_Height.log) ...
[g13_neoforge_BetterSpawner_Egg_Swap_Drop_Original] grass_y=-61 base_y=-60
[32m✔ neoforge  SPWN_EGG       2/2 通过[0m
[config] 已写入 E:\Jetbrains\project\IdeaProject\EasyTweak\neoforge\runs\client\config\easytweak.yaml  (g14_neoforge_BetterSpawner_Spawner_Height)
[game] 启动 gradlew :neoforge:runClient (端口 25828, 日志 auto_test_g14_neoforge_BetterSpawner_Spawner_Height.log) ...
[game] neoforge 客户端已关闭 (端口 25826)
[g14_fabric_BetterSpawner_Spawner_Height] grass_y=-61 base_y=-60
[2m⊘ fabric    SPWN_HEIGHT    跳过: 生成高度被重力下落抹平, RPC 无法读取生成瞬间坐标, 无法稳定断言[0m
[game] fabric 客户端已关闭 (端口 25728)
[config] 已写入 E:\Jetbrains\project\IdeaProject\EasyTweak\fabric\runs\client\config\easytweak.yaml  (g15_fabric_BetterSpawner_Disable_Light_Restriction)
[game] 启动 gradlew :fabric:runClient (端口 25730, 日志 auto_test_g15_fabric_BetterSpawner_Disable_Light_Restriction.log) ...
[g14_neoforge_BetterSpawner_Spawner_Height] grass_y=-61 base_y=-60
[2m⊘ neoforge  SPWN_HEIGHT    跳过: 生成高度被重力下落抹平, RPC 无法读取生成瞬间坐标, 无法稳定断言[0m
[game] neoforge 客户端已关闭 (端口 25828)
[config] 已写入 E:\Jetbrains\project\IdeaProject\EasyTweak\neoforge\runs\client\config\easytweak.yaml  (g15_neoforge_BetterSpawner_Disable_Light_Restriction)
[game] 启动 gradlew :neoforge:runClient (端口 25830, 日志 auto_test_g15_neoforge_BetterSpawner_Disable_Light_Restriction.log) ...
[g15_fabric_BetterSpawner_Disable_Light_Restriction] grass_y=-61 base_y=-60
[config] 已写入 E:\Jetbrains\project\IdeaProject\EasyTweak\fabric\runs\client\config\easytweak.yaml  (g16_fabric_BetterSpawner_Mob_Drop_Spawn_Egg)
[game] 启动 gradlew :fabric:runClient (端口 25732, 日志 auto_test_g16_fabric_BetterSpawner_Mob_Drop_Spawn_Egg.log) ...
[g15_neoforge_BetterSpawner_Disable_Light_Restriction] grass_y=-61 base_y=-60
[config] 已写入 E:\Jetbrains\project\IdeaProject\EasyTweak\neoforge\runs\client\config\easytweak.yaml  (g16_neoforge_BetterSpawner_Mob_Drop_Spawn_Egg)
[game] 启动 gradlew :neoforge:runClient (端口 25832, 日志 auto_test_g16_neoforge_BetterSpawner_Mob_Drop_Spawn_Egg.log) ...
[g16_fabric_BetterSpawner_Mob_Drop_Spawn_Egg] grass_y=-61 base_y=-60
[config] 已写入 E:\Jetbrains\project\IdeaProject\EasyTweak\fabric\runs\client\config\easytweak.yaml  (g17_fabric_BetterSpawner_Max_Nearby)
[game] 启动 gradlew :fabric:runClient (端口 25734, 日志 auto_test_g17_fabric_BetterSpawner_Max_Nearby.log) ...
[g16_neoforge_BetterSpawner_Mob_Drop_Spawn_Egg] grass_y=-61 base_y=-60
[32m✔ fabric    SPWN_LIGHT     1/1 通过[0m
[game] fabric 客户端已关闭 (端口 25730)
[config] 已写入 E:\Jetbrains\project\IdeaProject\EasyTweak\neoforge\runs\client\config\easytweak.yaml  (g17_neoforge_BetterSpawner_Max_Nearby)
[game] 启动 gradlew :neoforge:runClient (端口 25834, 日志 auto_test_g17_neoforge_BetterSpawner_Max_Nearby.log) ...
[g17_fabric_BetterSpawner_Max_Nearby] grass_y=-61 base_y=-60
[32m✔ neoforge  SPWN_LIGHT     1/1 通过[0m
[game] neoforge 客户端已关闭 (端口 25830)
[config] 已写入 E:\Jetbrains\project\IdeaProject\EasyTweak\fabric\runs\client\config\easytweak.yaml  (g18_fabric_BetterSpawner_Player_Range__BetterSpawner_Max_Nearby__Better)
[game] 启动 gradlew :fabric:runClient (端口 25736, 日志 auto_test_g18_fabric_BetterSpawner_Player_Range__BetterSpawner_Max_Nearby__Better.log) ...
[g17_neoforge_BetterSpawner_Max_Nearby] grass_y=-61 base_y=-60
[32m✔ fabric    SPWN_LOOTING   1/1 通过[0m
[game] fabric 客户端已关闭 (端口 25732)
[config] 已写入 E:\Jetbrains\project\IdeaProject\EasyTweak\neoforge\runs\client\config\easytweak.yaml  (g18_neoforge_BetterSpawner_Player_Range__BetterSpawner_Max_Nearby__Better)
[game] 启动 gradlew :neoforge:runClient (端口 25836, 日志 auto_test_g18_neoforge_BetterSpawner_Player_Range__BetterSpawner_Max_Nearby__Better.log) ...
[g18_fabric_BetterSpawner_Player_Range__BetterSpawner_Max_Nearby__Better] grass_y=-61 base_y=-60
[32m✔ neoforge  SPWN_LOOTING   1/1 通过[0m
[game] neoforge 客户端已关闭 (端口 25832)
[32m✔ fabric    SPWN_NEAR      4/4 通过[0m
[game] fabric 客户端已关闭 (端口 25734)
[config] 已写入 E:\Jetbrains\project\IdeaProject\EasyTweak\fabric\runs\client\config\easytweak.yaml  (g19_fabric_BetterSpawner_Disable_Fluid_Restriction__BetterSpawner_Disab)
[game] 启动 gradlew :fabric:runClient (端口 25738, 日志 auto_test_g19_fabric_BetterSpawner_Disable_Fluid_Restriction__BetterSpawner_Disab.log) ...
[g18_neoforge_BetterSpawner_Player_Range__BetterSpawner_Max_Nearby__Better] grass_y=-61 base_y=-60
[32m✔ neoforge  SPWN_NEAR      4/4 通过[0m
[game] neoforge 客户端已关闭 (端口 25834)
[config] 已写入 E:\Jetbrains\project\IdeaProject\EasyTweak\neoforge\runs\client\config\easytweak.yaml  (g19_neoforge_BetterSpawner_Disable_Fluid_Restriction__BetterSpawner_Disab)
[game] 启动 gradlew :neoforge:runClient (端口 25838, 日志 auto_test_g19_neoforge_BetterSpawner_Disable_Fluid_Restriction__BetterSpawner_Disab.log) ...
[g19_fabric_BetterSpawner_Disable_Fluid_Restriction__BetterSpawner_Disab] grass_y=-61 base_y=-60
[32m✔ fabric    SPWN_WATER     1/1 通过[0m
[game] fabric 客户端已关闭 (端口 25738)
[config] 已写入 E:\Jetbrains\project\IdeaProject\EasyTweak\fabric\runs\client\config\easytweak.yaml  (g20_fabric_Enchantment_Never_Expensive)
[game] 启动 gradlew :fabric:runClient (端口 25740, 日志 auto_test_g20_fabric_Enchantment_Never_Expensive.log) ...
[g19_neoforge_BetterSpawner_Disable_Fluid_Restriction__BetterSpawner_Disab] grass_y=-61 base_y=-60
[32m✔ fabric    SPWN_PARAM     7/7 通过[0m
[game] fabric 客户端已关闭 (端口 25736)
[32m✔ neoforge  SPWN_WATER     1/1 通过[0m
[config] 已写入 E:\Jetbrains\project\IdeaProject\EasyTweak\neoforge\runs\client\config\easytweak.yaml  (g20_neoforge_Enchantment_Never_Expensive)
[game] 启动 gradlew :neoforge:runClient (端口 25840, 日志 auto_test_g20_neoforge_Enchantment_Never_Expensive.log) ...
[game] neoforge 客户端已关闭 (端口 25838)
[g20_fabric_Enchantment_Never_Expensive] grass_y=-61 base_y=-60
[2m⊘ fabric    ENCH_ANVIL     跳过: MCTest 无读取 AnvilMenu.cost 的 RPC, 无法稳定构造花费 >39 的合成操作[0m
[32m✔ neoforge  SPWN_PARAM     7/7 通过[0m
[game] fabric 客户端已关闭 (端口 25740)
[game] neoforge 客户端已关闭 (端口 25836)
[config] 已写入 E:\Jetbrains\project\IdeaProject\EasyTweak\fabric\runs\client\config\easytweak.yaml  (g21_fabric_Enchantment_Disable_Enchantments_Conflict)
[game] 启动 gradlew :fabric:runClient (端口 25742, 日志 auto_test_g21_fabric_Enchantment_Disable_Enchantments_Conflict.log) ...
[g20_neoforge_Enchantment_Never_Expensive] grass_y=-61 base_y=-60
[2m⊘ neoforge  ENCH_ANVIL     跳过: MCTest 无读取 AnvilMenu.cost 的 RPC, 无法稳定构造花费 >39 的合成操作[0m
[game] neoforge 客户端已关闭 (端口 25840)
[config] 已写入 E:\Jetbrains\project\IdeaProject\EasyTweak\neoforge\runs\client\config\easytweak.yaml  (g21_neoforge_Enchantment_Disable_Enchantments_Conflict)
[game] 启动 gradlew :neoforge:runClient (端口 25842, 日志 auto_test_g21_neoforge_Enchantment_Disable_Enchantments_Conflict.log) ...
[g21_fabric_Enchantment_Disable_Enchantments_Conflict] grass_y=-61 base_y=-60
[32m✔ fabric    ENCH_CONFLICT  2/2 通过[0m
[game] fabric 客户端已关闭 (端口 25742)
[config] 已写入 E:\Jetbrains\project\IdeaProject\EasyTweak\fabric\runs\client\config\easytweak.yaml  (g22_fabric_Enchantment_Better_Crossbow)
[game] 启动 gradlew :fabric:runClient (端口 25744, 日志 auto_test_g22_fabric_Enchantment_Better_Crossbow.log) ...
[g21_neoforge_Enchantment_Disable_Enchantments_Conflict] grass_y=-61 base_y=-60
[32m✔ neoforge  ENCH_CONFLICT  2/2 通过[0m
[config] 已写入 E:\Jetbrains\project\IdeaProject\EasyTweak\neoforge\runs\client\config\easytweak.yaml  (g22_neoforge_Enchantment_Better_Crossbow)
[game] 启动 gradlew :neoforge:runClient (端口 25844, 日志 auto_test_g22_neoforge_Enchantment_Better_Crossbow.log) ...
[game] neoforge 客户端已关闭 (端口 25842)
[g22_fabric_Enchantment_Better_Crossbow] grass_y=-61 base_y=-60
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
[game] fabric 客户端已关闭 (端口 25704)
[32m✔ fabric    ENCH_XBOW      3/3 通过[0m
[config] 已写入 E:\Jetbrains\project\IdeaProject\EasyTweak\fabric\runs\client\config\easytweak.yaml  (g23_fabric_Enchantment_Real_Infinity)
[game] 启动 gradlew :fabric:runClient (端口 25746, 日志 auto_test_g23_fabric_Enchantment_Real_Infinity.log) ...
[game] fabric 客户端已关闭 (端口 25744)
[g22_neoforge_Enchantment_Better_Crossbow] grass_y=-61 base_y=-60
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
[game] neoforge 客户端已关闭 (端口 25804)
[32m✔ neoforge  ENCH_XBOW      3/3 通过[0m
[config] 已写入 E:\Jetbrains\project\IdeaProject\EasyTweak\neoforge\runs\client\config\easytweak.yaml  (g23_neoforge_Enchantment_Real_Infinity)
[game] 启动 gradlew :neoforge:runClient (端口 25846, 日志 auto_test_g23_neoforge_Enchantment_Real_Infinity.log) ...
[game] neoforge 客户端已关闭 (端口 25844)
[g23_fabric_Enchantment_Real_Infinity] grass_y=-61 base_y=-60
[config] 已写入 E:\Jetbrains\project\IdeaProject\EasyTweak\fabric\runs\client\config\easytweak.yaml  (g24_fabric_Enchantment_Better_Mending)
[game] 启动 gradlew :fabric:runClient (端口 25748, 日志 auto_test_g24_fabric_Enchantment_Better_Mending.log) ...
[32m✔ fabric    ENCH_INFIN     4/4 通过[0m
[game] fabric 客户端已关闭 (端口 25746)
[g23_neoforge_Enchantment_Real_Infinity] grass_y=-61 base_y=-60
[32m✔ neoforge  ENCH_INFIN     4/4 通过[0m
[config] 已写入 E:\Jetbrains\project\IdeaProject\EasyTweak\neoforge\runs\client\config\easytweak.yaml  (g24_neoforge_Enchantment_Better_Mending)
[game] 启动 gradlew :neoforge:runClient (端口 25848, 日志 auto_test_g24_neoforge_Enchantment_Better_Mending.log) ...
[game] neoforge 客户端已关闭 (端口 25846)
[g24_fabric_Enchantment_Better_Mending] grass_y=-61 base_y=-60
[32m✔ fabric    ENCH_MEND      2/2 通过[0m
[game] fabric 客户端已关闭 (端口 25748)
[config] 已写入 E:\Jetbrains\project\IdeaProject\EasyTweak\fabric\runs\client\config\easytweak.yaml  (g25_fabric_StackableItem_Potions__StackableItem_Snowball__StackableItem)
[game] 启动 gradlew :fabric:runClient (端口 25750, 日志 auto_test_g25_fabric_StackableItem_Potions__StackableItem_Snowball__StackableItem.log) ...
[g24_neoforge_Enchantment_Better_Mending] grass_y=-61 base_y=-60
[32m✔ neoforge  ENCH_MEND      2/2 通过[0m
[game] neoforge 客户端已关闭 (端口 25848)
[config] 已写入 E:\Jetbrains\project\IdeaProject\EasyTweak\neoforge\runs\client\config\easytweak.yaml  (g25_neoforge_StackableItem_Potions__StackableItem_Snowball__StackableItem)
[game] 启动 gradlew :neoforge:runClient (端口 25850, 日志 auto_test_g25_neoforge_StackableItem_Potions__StackableItem_Snowball__StackableItem.log) ...
[g25_fabric_StackableItem_Potions__StackableItem_Snowball__StackableItem] grass_y=-61 base_y=-60
[32m✔ fabric    STACK_ITEMS    3/3 通过[0m
[config] 已写入 E:\Jetbrains\project\IdeaProject\EasyTweak\fabric\runs\client\config\easytweak.yaml  (g26_fabric_LootTable_Always_Drop_Blaze_Rod)
[game] 启动 gradlew :fabric:runClient (端口 25752, 日志 auto_test_g26_fabric_LootTable_Always_Drop_Blaze_Rod.log) ...
[game] fabric 客户端已关闭 (端口 25750)
[g25_neoforge_StackableItem_Potions__StackableItem_Snowball__StackableItem] grass_y=-61 base_y=-60
[32m✔ neoforge  STACK_ITEMS    3/3 通过[0m
[config] 已写入 E:\Jetbrains\project\IdeaProject\EasyTweak\neoforge\runs\client\config\easytweak.yaml  (g26_neoforge_LootTable_Always_Drop_Blaze_Rod)
[game] 启动 gradlew :neoforge:runClient (端口 25852, 日志 auto_test_g26_neoforge_LootTable_Always_Drop_Blaze_Rod.log) ...
[game] neoforge 客户端已关闭 (端口 25850)
[g26_fabric_LootTable_Always_Drop_Blaze_Rod] grass_y=-61 base_y=-60
[config] 已写入 E:\Jetbrains\project\IdeaProject\EasyTweak\fabric\runs\client\config\easytweak.yaml  (g27_fabric_LootTable_Mineable_Budding_Amethyst)
[game] 启动 gradlew :fabric:runClient (端口 25754, 日志 auto_test_g27_fabric_LootTable_Mineable_Budding_Amethyst.log) ...
[g26_neoforge_LootTable_Always_Drop_Blaze_Rod] grass_y=-61 base_y=-60
[32m✔ fabric    LOOT_BLAZE     1/1 通过[0m
[game] fabric 客户端已关闭 (端口 25752)
[config] 已写入 E:\Jetbrains\project\IdeaProject\EasyTweak\neoforge\runs\client\config\easytweak.yaml  (g27_neoforge_LootTable_Mineable_Budding_Amethyst)
[game] 启动 gradlew :neoforge:runClient (端口 25854, 日志 auto_test_g27_neoforge_LootTable_Mineable_Budding_Amethyst.log) ...
[g27_fabric_LootTable_Mineable_Budding_Amethyst] grass_y=-61 base_y=-60
[32m✔ neoforge  LOOT_BLAZE     1/1 通过[0m
[32m✔ fabric    LOOT_AMETH     1/1 通过[0m
[game] fabric 客户端已关闭 (端口 25754)
[game] neoforge 客户端已关闭 (端口 25852)
[config] 已写入 E:\Jetbrains\project\IdeaProject\EasyTweak\fabric\runs\client\config\easytweak.yaml  (g28_fabric_LootTable_Wither_Skeleton_Drop_Skull)
[game] 启动 gradlew :fabric:runClient (端口 25756, 日志 auto_test_g28_fabric_LootTable_Wither_Skeleton_Drop_Skull.log) ...
[g27_neoforge_LootTable_Mineable_Budding_Amethyst] grass_y=-61 base_y=-60
[32m✔ neoforge  LOOT_AMETH     1/1 通过[0m
[game] neoforge 客户端已关闭 (端口 25854)
[config] 已写入 E:\Jetbrains\project\IdeaProject\EasyTweak\neoforge\runs\client\config\easytweak.yaml  (g28_neoforge_LootTable_Wither_Skeleton_Drop_Skull)
[game] 启动 gradlew :neoforge:runClient (端口 25856, 日志 auto_test_g28_neoforge_LootTable_Wither_Skeleton_Drop_Skull.log) ...
[g28_fabric_LootTable_Wither_Skeleton_Drop_Skull] grass_y=-61 base_y=-60
[config] 已写入 E:\Jetbrains\project\IdeaProject\EasyTweak\fabric\runs\client\config\easytweak.yaml  (g29_fabric_MobActivity_Disable_Piglin_Zombify)
[game] 启动 gradlew :fabric:runClient (端口 25758, 日志 auto_test_g29_fabric_MobActivity_Disable_Piglin_Zombify.log) ...
[g28_neoforge_LootTable_Wither_Skeleton_Drop_Skull] grass_y=-61 base_y=-60
[config] 已写入 E:\Jetbrains\project\IdeaProject\EasyTweak\neoforge\runs\client\config\easytweak.yaml  (g29_neoforge_MobActivity_Disable_Piglin_Zombify)
[game] 启动 gradlew :neoforge:runClient (端口 25858, 日志 auto_test_g29_neoforge_MobActivity_Disable_Piglin_Zombify.log) ...
[g29_fabric_MobActivity_Disable_Piglin_Zombify] grass_y=-61 base_y=-60
[config] 已写入 E:\Jetbrains\project\IdeaProject\EasyTweak\fabric\runs\client\config\easytweak.yaml  (g30_fabric_MobActivity_Creeper_Attack_Snow_Golem)
[game] 启动 gradlew :fabric:runClient (端口 25760, 日志 auto_test_g30_fabric_MobActivity_Creeper_Attack_Snow_Golem.log) ...
[g29_neoforge_MobActivity_Disable_Piglin_Zombify] grass_y=-61 base_y=-60
[32m✔ fabric    ACT_PIGLIN     3/3 通过[0m
[game] fabric 客户端已关闭 (端口 25758)
[config] 已写入 E:\Jetbrains\project\IdeaProject\EasyTweak\neoforge\runs\client\config\easytweak.yaml  (g30_neoforge_MobActivity_Creeper_Attack_Snow_Golem)
[game] 启动 gradlew :neoforge:runClient (端口 25860, 日志 auto_test_g30_neoforge_MobActivity_Creeper_Attack_Snow_Golem.log) ...
[g30_fabric_MobActivity_Creeper_Attack_Snow_Golem] grass_y=-61 base_y=-60
[32m✔ neoforge  ACT_PIGLIN     3/3 通过[0m
[config] 已写入 E:\Jetbrains\project\IdeaProject\EasyTweak\fabric\runs\client\config\easytweak.yaml  (g31_fabric_Recipes_Budding_Amethyst)
[game] 启动 gradlew :fabric:runClient (端口 25762, 日志 auto_test_g31_fabric_Recipes_Budding_Amethyst.log) ...
[game] neoforge 客户端已关闭 (端口 25858)
[g30_neoforge_MobActivity_Creeper_Attack_Snow_Golem] grass_y=-61 base_y=-60
[32m✔ fabric    ACT_SNOWGOLEM  4/4 通过[0m
[game] fabric 客户端已关闭 (端口 25760)
[config] 已写入 E:\Jetbrains\project\IdeaProject\EasyTweak\neoforge\runs\client\config\easytweak.yaml  (g31_neoforge_Recipes_Budding_Amethyst)
[game] 启动 gradlew :neoforge:runClient (端口 25862, 日志 auto_test_g31_neoforge_Recipes_Budding_Amethyst.log) ...
[g31_fabric_Recipes_Budding_Amethyst] grass_y=-61 base_y=-60
[32m✔ neoforge  ACT_SNOWGOLEM  4/4 通过[0m
[32m✔ fabric    RECIPE_BUD     1/1 通过[0m
[config] 已写入 E:\Jetbrains\project\IdeaProject\EasyTweak\fabric\runs\client\config\easytweak.yaml  (g32_fabric_Recipes_Enchanted_Golden_Apple)
[game] 启动 gradlew :fabric:runClient (端口 25764, 日志 auto_test_g32_fabric_Recipes_Enchanted_Golden_Apple.log) ...
[game] neoforge 客户端已关闭 (端口 25860)
[game] fabric 客户端已关闭 (端口 25762)
[g31_neoforge_Recipes_Budding_Amethyst] grass_y=-61 base_y=-60
[32m✔ neoforge  RECIPE_BUD     1/1 通过[0m
[config] 已写入 E:\Jetbrains\project\IdeaProject\EasyTweak\neoforge\runs\client\config\easytweak.yaml  (g32_neoforge_Recipes_Enchanted_Golden_Apple)
[game] 启动 gradlew :neoforge:runClient (端口 25864, 日志 auto_test_g32_neoforge_Recipes_Enchanted_Golden_Apple.log) ...
[game] neoforge 客户端已关闭 (端口 25862)
[g32_fabric_Recipes_Enchanted_Golden_Apple] grass_y=-61 base_y=-60
[32m✔ fabric    RECIPE_EGA     1/1 通过[0m
[game] fabric 客户端已关闭 (端口 25764)
[g32_neoforge_Recipes_Enchanted_Golden_Apple] grass_y=-61 base_y=-60
[32m✔ fabric    LOOT_WITHER    1/1 通过[0m
[game] fabric 客户端已关闭 (端口 25756)
[32m✔ neoforge  RECIPE_EGA     1/1 通过[0m
[game] neoforge 客户端已关闭 (端口 25864)
[32m✔ neoforge  LOOT_WITHER    1/1 通过[0m
[game] neoforge 客户端已关闭 (端口 25856)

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

- 耗时: 23.8 分钟
- 退出码: 0
