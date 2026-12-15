"""可堆叠物品 - 最大堆叠数量自定义.

ON  (Potions=16, Snowball=64, Bed=8): 药水 16/雪球 64/床 8 可堆叠.
OFF (负控): 原版堆叠上限 (药水 1/雪球 16/床 1).

判定: 给予超限数量后统计背包内该物品的独立堆叠数 (cmd_count 正则).
流程: 给予 -> 隔刻断言堆叠数 -> 清空 -> 下一件.
"""
def stack_spec(sid, cases):
    """cases: [(item, give_n, expect_stacks)]; 给予后隔刻断言, 再清空换下一件。"""
    timeline = []
    tick = 0
    for item, n, stacks in cases:
        timeline.append({"tick": tick, "actions": [{"a": "give", "item": item, "count": n}]})
        tick += 6
        timeline.append({"tick": tick, "expect": [
            {"e": "cmd_count", "cmd": "data get entity @s Inventory",
             "pattern": f'id:\\s*"minecraft:{item}"', "min": stacks, "max": stacks},
        ], "actions": [{"a": "cmd", "cmd": f"clear @s minecraft:{item}"}]})
        tick += 6
    return {
        "id": sid, "title": "可堆叠物品",
        "space": [3, 3, 3],
        "blocks": [],
        "timeline": timeline,
    }


SPEC_ON = stack_spec("STACK_ITEMS", [("potion", 32, 2), ("snowball", 70, 2), ("white_bed", 10, 2)])
SPEC_OFF = stack_spec("STACK_ITEMS_OFF",
                      [("potion", 4, 4), ("snowball", 20, 2), ("white_bed", 3, 3)])
