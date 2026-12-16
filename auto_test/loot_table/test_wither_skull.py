"""战利品 - 凋灵骷髅无玩家击杀掉落 (统计).

ON  (Wither_Skeleton_Drop_Skull=true): 凋灵骷髅死于任何伤害来源时掉落煤炭/骨头/头颅.
OFF (负控): 原版必须玩家击杀, generic_kill 死亡不掉落.

流程: 网格召唤 300 只无 AI 凋灵骷髅后用 genericKill 批量击杀.
判定 (tick 30): ON 三种掉落各至少 1 个; OFF 煤炭与骨头正常掉落
(原版无玩家击杀限制) 且头颅不出现.
"""
from helpers import damage_grid, spawn_grid


def wither_spec(sid, expect_drops):
    # 原版煤炭/骨头无玩家击杀限制, 仅头颅要求玩家击杀; ON 相位使头颅在
    # 任意伤害来源下也掉落. 负控断言: 常规掉落仍在 (证明击杀有效) 且头颅不出现.
    items = [["wither_skeleton_skull", 1], ["coal", 1], ["bone", 1]] if expect_drops \
        else [["coal", 1], ["bone", 1]]
    forbid = ["wither_skeleton_skull"] if not expect_drops else []
    return {
        "id": sid, "title": "凋灵骷髅无玩家击杀掉落 (统计)",
        "space": [22, 5, 16],
        "blocks": [],
        "timeline": [
            {"tick": 0, "actions": [
                {"a": "tp_rel", "d": [11, 0, 8]},
            ] + spawn_grid("wither_skeleton", "et_ws", 300, 20)},
            {"tick": 8, "actions": damage_grid("et_ws", 300)},
            {"tick": 30, "expect": [
                {"e": "item_entities",
                 "items": items,
                 "forbid": forbid},
            ]},
        ],
    }


SPEC_ON = wither_spec("LOOT_WITHER", True)
SPEC_OFF = wither_spec("LOOT_WITHER_OFF", False)
