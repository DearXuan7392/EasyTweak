"""战利品 - 烈焰人无玩家击杀掉落烈焰棒 (统计).

ON  (Always_Drop_Blaze_Rod=true): 烈焰人死于任何伤害来源时按原版概率掉落烈焰棒.
OFF (负控): 原版必须玩家击杀, generic_kill 死亡不掉落.

流程: 网格召唤 30 只无 AI 烈焰人后用 genericKill 批量击杀 (非玩家来源).
判定 (tick 20): ON 至少掉落 3 根烈焰棒; OFF 不掉落.
"""
from helpers import damage_grid, spawn_grid


def blaze_spec(sid, expect_rods):
    return {
        "id": sid, "title": "烈焰棒无玩家击杀掉落 (统计)",
        "space": [12, 5, 12],
        "blocks": [],
        "timeline": [
            {"tick": 0, "actions": [
                {"a": "tp_rel", "d": [6, 0, 6]},
            ] + spawn_grid("blaze", "et_bl", 30, 6, y=1)},
            {"tick": 5, "actions": damage_grid("et_bl", 30)},
            {"tick": 20, "expect": [
                {"e": "item_entities",
                 "items": [["blaze_rod", 3]] if expect_rods else [],
                 "forbid": [] if expect_rods else ["blaze_rod"]},
            ]},
        ],
    }


SPEC_ON = blaze_spec("LOOT_BLAZE", True)
SPEC_OFF = blaze_spec("LOOT_BLAZE_OFF", False)
