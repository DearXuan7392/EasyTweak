"""附魔 - 经验修补直接消耗玩家经验修复.

ON  (Better_Mending=true): 带 mending 的受损铁镐挖掘方块时, 消耗玩家经验抵消损坏,
    工具修复至完好 (damage 0), 消耗经验 = 修复耐久 / 2 (奇偶交替补偿).
OFF (负控): 原版耐久 -1 (damage 51), 经验不变.

流程: 100 经验 + damage 50 的经验修补铁镐, 挖掘 1 块石头.
判定 (tick 5):
  - ON: XpTotal == 74 (消耗 26 经验) 且主手铁镐 damage 0
  - OFF: XpTotal == 100 且主手铁镐 damage 51
"""
"""附魔 - 经验修补直接消耗玩家经验修复.

ON  (Better_Mending=true): 带 mending 的受损铁镐挖掘方块时, 消耗玩家经验抵消损坏,
    工具修复至完好 (damage 0), 消耗经验 = 修复耐久 / 2 (奇偶交替补偿).
OFF (负控): 原版耐久 -1 (damage 51), 经验不变 (经验先清零再给予 100 点,
原版经验修补只在拾取经验球时生效, 挖掘不触发, 经验保持 100).

注意: 26.1 的 /xp set 0 points 只调整当前级进度、不清空累计经验 (totalExperience
残留), 因此测试用大额负数 /xp add 归零经验.

流程: 100 经验 + damage 50 的经验修补铁镐, 挖掘 1 块石头.
判定 (tick 5):
  - ON: XpTotal == 74 (消耗 26 经验) 且主手铁镐 damage 0
  - OFF: XpTotal == 100 且主手铁镐 damage 51
"""
def mending_spec(sid, expect_better):
    damage_check = ({"e": "cmd",
                     "cmd": "execute if items entity @s weapon.mainhand "
                            "minecraft:iron_pickaxe[minecraft:damage~{damage:0}] run say REPAIRED",
                     "contains": "REPAIRED"} if expect_better else
                    {"e": "cmd",
                     "cmd": "execute if items entity @s weapon.mainhand "
                            "minecraft:iron_pickaxe[minecraft:damage~{damage:51}] run say DUR51",
                     "contains": "DUR51"})
    return {
        "id": sid, "title": "经验修补",
        "space": [5, 4, 5],
        "blocks": [{"pos": [0, 0, 0], "id": "minecraft:stone"}],
        "timeline": [
            {"tick": 0, "actions": [
                {"a": "cmd", "cmd": "gamemode survival"},
                # 大额负数把累计经验真正归零 (xp set 0 points 不清 totalExperience)
                {"a": "cmd", "cmd": "xp add @s -100000 points"},
                {"a": "cmd", "cmd": "xp add @s 100 points"},
                {"a": "give", "item": "iron_pickaxe", "count": 1,
                 "comps": '[minecraft:damage=50,minecraft:enchantments={"minecraft:mending":1}]'},
                {"a": "select", "item": "iron_pickaxe"},
                {"a": "tp_rel", "d": [2, 0, 1]},
                {"a": "break_rel", "d": [0, 0, 0], "timeout": 400},
            ]},
            {"tick": 5, "expect": [
                {"e": "entity_data", "selector": "@s", "key": "XpTotal", "op": "==",
                 "value": 74 if expect_better else 100},
                damage_check,
            ]},
        ],
    }


SPEC_ON = mending_spec("ENCH_MEND", True)
SPEC_OFF = mending_spec("ENCH_MEND_OFF", False)
