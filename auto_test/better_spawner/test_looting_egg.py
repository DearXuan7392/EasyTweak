"""更好的刷怪笼 - 抢夺掉落刷怪蛋 (强化包, 统计).

ON  (Mob_Drop_Spawn_Egg=true): 玩家用抢夺 III 武器击杀 100 只僵尸, 按抢夺等级概率掉落僵尸刷怪蛋.
OFF (负控): 原版击杀不掉落刷怪蛋.

流程: 生存模式 + 抢夺 III 下界合金剑, 网格召唤 100 只无 AI 僵尸后批量击杀.
判定 (tick 20): ON 至少出现 1 个僵尸刷怪蛋; OFF 不出现.
"""
from helpers import damage_grid, spawn_grid


def looting_spec(sid, expect_egg):
    tick0 = [
        {"a": "cmd", "cmd": "gamemode survival"},
        {"a": "give", "item": "netherite_sword", "count": 1},
        {"a": "cmd", "cmd": "item replace entity @s weapon.mainhand with "
         "minecraft:netherite_sword[minecraft:enchantments={\"minecraft:looting\":3}]"},
        {"a": "tp_rel", "d": [6, 0, 6]},
    ] + spawn_grid("zombie", "et_zom", 100, 10)
    return {
        "id": sid, "title": "抢夺掉落刷怪蛋 (统计)",
        "space": [13, 5, 13],
        "blocks": [],
        "timeline": [
            {"tick": 0, "actions": tick0},
            {"tick": 5, "actions": damage_grid("et_zom", 100, "minecraft:player_attack", True)},
            {"tick": 20, "expect": [
                {"e": "item_entities",
                 "items": [["zombie_spawn_egg", 1]] if expect_egg else [],
                 "forbid": [] if expect_egg else ["zombie_spawn_egg"]},
            ]},
        ],
    }


SPEC_ON = looting_spec("SPWN_LOOTING", True)
SPEC_OFF = looting_spec("SPWN_LOOTING_OFF", False)
