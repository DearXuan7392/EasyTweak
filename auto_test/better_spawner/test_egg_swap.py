"""更好的刷怪笼 - 刷怪蛋改写类型掉出原蛋 (强化包).

ON  (Egg_Swap_Drop_Original=true): 对刷怪笼使用骷髅刷怪蛋改写怪物类型后, 刷怪笼掉出原本的僵尸刷怪蛋.
OFF (负控): 原版改写不掉出原刷怪蛋.

流程: 玩家持骷髅刷怪蛋右键刷怪笼.
判定 (tick 8): 刷怪笼 SpawnData 变为骷髅; ON 掉出僵尸刷怪蛋, OFF 不掉.
"""
SPAWNER_NBT = 'minecraft:spawner{SpawnData:{entity:{id:"minecraft:zombie"}},Delay:2s}'


def spawner_egg_spec(sid, expect_egg):
    return {
        "id": sid, "title": "刷怪蛋改写类型掉出原蛋",
        "space": [6, 6, 6],
        "blocks": [{"pos": [0, 0, 0], "id": "minecraft:stone"},
                   {"pos": [0, 1, 0], "id": SPAWNER_NBT}],
        "timeline": [
            {"tick": 0, "actions": [
                {"a": "tp_rel", "d": [2, 0, 2]},
                {"a": "give", "item": "skeleton_spawn_egg", "count": 1},
                {"a": "select", "item": "skeleton_spawn_egg"},
                {"a": "use_on_rel", "d": [0, 1, 0]},
            ]},
            {"tick": 8, "expect": [
                {"e": "nbt_contains", "pos": [0, 1, 0], "text": "minecraft:skeleton"},
                {"e": "item_entities",
                 "items": [["zombie_spawn_egg", 1]] if expect_egg else [],
                 "forbid": [] if expect_egg else ["zombie_spawn_egg"]},
            ]},
        ],
    }


SPEC_ON = spawner_egg_spec("SPWN_EGG", True)
SPEC_OFF = spawner_egg_spec("SPWN_EGG_OFF", False)
