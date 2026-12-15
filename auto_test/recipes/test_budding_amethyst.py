"""配方 - 紫水晶母岩 (4 紫水晶块, 2x2).

ON  (Budding_Amethyst=true): 配方注册且可通过配方书合成.
OFF (负控): 配方未注册, recipe give 解锁失败, 合成无产物.

实现要点: MCTest 的 craft RPC 对 2x2 配方返回 crafts=0 (静默失败),
因此本测试使用 craft2 动作 —— 打开背包手动点击 2x2 合成格完成合成.

判定 (tick 25): 背包是否出现 budding_amethyst (nbt 断言, 与本地化无关).
"""
from helpers import say_items, say_items_not


def recipe_spec(sid, expect_ok):
    gives = [{"a": "give", "item": "amethyst_block", "count": 4}]
    unlock = [{"a": "cmd", "cmd": "recipe give @s easytweak:budding_amethyst"}] if expect_ok else []
    return {
        "id": sid, "title": "配方 budding_amethyst",
        "space": [4, 4, 4],
        "blocks": [{"pos": [0, 0, 0], "id": "minecraft:crafting_table"}],
        "timeline": [
            {"tick": 0, "actions": [{"a": "tp_rel", "d": [2, 0, 2]}] + gives + unlock},
            {"tick": 8, "actions": [{"a": "craft2", "item": "amethyst_block"}]},
            {"tick": 25, "expect": [
                say_items("budding_amethyst", "CRAFTED_OK") if expect_ok
                else say_items_not("budding_amethyst", "CRAFTED_OK"),
            ], "actions": [
                {"a": "cmd", "cmd": "clear @s minecraft:budding_amethyst"},
                {"a": "cmd", "cmd": "kill @e[type=item]"},
            ]},
        ],
    }


SPEC_ON = recipe_spec("RECIPE_BUD", True)
SPEC_OFF = recipe_spec("RECIPE_BUD_OFF", False)
