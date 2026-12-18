"""战利品 - 紫水晶母岩挖掘掉落自身.

ON  (Drop_Budding_Amethyst_Itself=true): 生存模式铁镐挖掘母岩掉落母岩方块.
OFF (负控): 原版母岩不可掉落.

判定 (tick 5): 是否出现 budding_amethyst 掉落物.
"""
def mineable_spec(sid, expect_drop):
    return {
        "id": sid, "title": "紫水晶母岩掉落自身",
        "space": [5, 4, 5],
        "blocks": [{"pos": [0, 0, 0], "id": "minecraft:budding_amethyst"}],
        "timeline": [
            {"tick": 0, "actions": [
                {"a": "cmd", "cmd": "gamemode survival"},
                {"a": "give", "item": "iron_pickaxe", "count": 1},
                {"a": "select", "item": "iron_pickaxe"},
                {"a": "tp_rel", "d": [2, 0, 1]},
                {"a": "break_rel", "d": [0, 0, 0], "timeout": 400},
            ]},
            {"tick": 5, "expect": [
                {"e": "item_entities",
                 "items": [["budding_amethyst", 1]] if expect_drop else [],
                 "forbid": [] if expect_drop else ["budding_amethyst"]},
            ]},
        ],
    }


SPEC_ON = mineable_spec("LOOT_AMETH", True)
SPEC_OFF = mineable_spec("LOOT_AMETH_OFF", False)
