# 战利品（LootTable）

对应配置分类 `LootTable`，验证三项战利品改动。每项均有 ON / OFF 负控；批量掉落测试采用统计断言。

## 烈焰人无玩家击杀掉落烈焰棒（test_blaze_rod.py，LOOT_BLAZE）

验证配置：`Always_Drop_Blaze_Rod`。

1. 网格召唤 30 只无 AI 烈焰人（持久化，不消失），用非玩家来源（genericKill）批量击杀。
2. 1 秒（20 刻）后统计掉落物：
   - ON：至少 3 根烈焰棒（原版掉落概率 50%，30 只应稳定出现）；
   - OFF：0 根（原版必须玩家击杀才掉落）。

## 凋灵骷髅无玩家击杀掉落（test_wither_skull.py，LOOT_WITHER）

验证配置：`Wither_Skeleton_Drop_Skull`。

1. 网格召唤 300 只无 AI 凋灵骷髅（持久化），用非玩家来源（genericKill）批量击杀。
2. 约 1.5 秒（30 刻）后统计掉落物：
   - ON：头颅、煤炭、骨头三种各至少 1 个（原版掉落概率 2.5% / 66.7% / 100%，300 只应全部出现）；
   - OFF：煤炭与骨头正常掉落（原版无玩家击杀限制，同时证明批量击杀有效），头颅不出现（原版必须玩家击杀）。

## 紫水晶母岩可挖掘（test_budding_amethyst_mine.py，LOOT_AMETH）

验证配置：`Mineable_Budding_Amethyst`。

1. 放置一块紫水晶母岩，生存模式玩家持铁镐挖掘。
2. 约 0.25 秒（5 刻）后判定掉落物：
   - ON：出现紫水晶母岩掉落物；
   - OFF：不出现（原版母岩不可获取）。
