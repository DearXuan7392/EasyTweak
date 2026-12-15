"""附魔 - 移除原版附魔互斥.

ON  (Disable_Enchantments_Conflict=true): 已有亡灵杀手 III 的铁剑可再附魔锋利 III.
OFF (负控): 原版两附魔互斥, 第二次附魔失败.

判定 (tick 5): 铁剑背包数据中是否同时存在锋利与亡灵杀手.
"""
def conflict_spec(sid, expect_ok):
    return {
        "id": sid, "title": "附魔互斥",
        "space": [4, 4, 4],
        "blocks": [],
        "timeline": [
            {"tick": 0, "actions": [
                {"a": "give", "item": "iron_sword", "count": 1,
                 "comps": '[minecraft:enchantments={"minecraft:smite":3}]'},
                {"a": "select", "item": "iron_sword"},
                {"a": "cmd", "cmd": "enchant @s minecraft:sharpness 3"},
            ]},
            {"tick": 5, "expect": [
                {"e": "cmd" if expect_ok else "cmd_not",
                 "cmd": "data get entity @s Inventory", "contains": "minecraft:sharpness"},
                {"e": "cmd", "cmd": "data get entity @s Inventory",
                 "contains": "minecraft:smite"},
            ]},
        ],
    }


SPEC_ON = conflict_spec("ENCH_CONFLICT", True)
SPEC_OFF = conflict_spec("ENCH_CONFLICT_OFF", False)
