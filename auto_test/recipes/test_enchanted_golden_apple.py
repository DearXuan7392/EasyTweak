"""配方 - 附魔金苹果 (8 金块 + 1 苹果, 3x3).

ON  (Enchanted_Golden_Apple=true): 配方注册且可通过配方书合成.
OFF (负控): 配方未注册, recipe give 解锁失败, 合成无产物.

判定 (tick 25): 背包是否出现 enchanted_golden_apple (nbt 断言, 与本地化无关).
"""
from helpers import say_items, say_items_not


def recipe_spec(sid, expect_ok):
    gives = [{"a": "give", "item": "apple", "count": 1},
             {"a": "give", "item": "gold_block", "count": 8}]
    unlock = [{"a": "cmd", "cmd": "recipe give @s easytweak:enchanted_golden_apple"}] if expect_ok else []
    return {
        "id": sid, "title": "配方 enchanted_golden_apple",
        "space": [4, 4, 4],
        "blocks": [{"pos": [0, 0, 0], "id": "minecraft:crafting_table"}],
        "timeline": [
            {"tick": 0, "actions": [{"a": "tp_rel", "d": [2, 0, 2]}] + gives + unlock},
            {"tick": 8, "actions": [{"a": "craft", "item": "minecraft:enchanted_golden_apple", "times": 1}]},
            {"tick": 25, "expect": [
                say_items("enchanted_golden_apple", "CRAFTED_OK") if expect_ok
                else say_items_not("enchanted_golden_apple", "CRAFTED_OK"),
            ], "actions": [{"a": "cmd", "cmd": "clear @s minecraft:enchanted_golden_apple"}]},
        ],
    }


SPEC_ON = recipe_spec("RECIPE_EGA", True)
SPEC_OFF = recipe_spec("RECIPE_EGA_OFF", False)
