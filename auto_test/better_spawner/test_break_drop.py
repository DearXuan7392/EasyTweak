"""更好的刷怪笼 - 挖掘掉落 (强化包).

ON  (Drop_Spawner_Itself=true, No_Experience=true): 生存模式铁镐挖掘刷怪笼掉落刷怪笼方块自身, 不掉落经验.
OFF (负控): 原版刷怪笼不可拾取, 挖掘仅掉落经验.

流程: 生存模式 + 抗性, 发放铁镐, 挖掘刷怪笼.
判定 (tick 5): ON 出现刷怪笼掉落物且无经验球; OFF 相反.
"""
SPAWNER_NBT = 'minecraft:spawner{SpawnData:{entity:{id:"minecraft:zombie"}},Delay:2s}'


def spawner_break_spec(sid, expect_drop):
    return {
        "id": sid, "title": "挖掘刷怪笼掉落与经验",
        "space": [6, 6, 6],
        "blocks": [{"pos": [0, 0, 0], "id": "minecraft:stone"},
                   {"pos": [0, 1, 0], "id": SPAWNER_NBT}],
        "timeline": [
            {"tick": 0, "actions": [
                {"a": "cmd", "cmd": "gamemode survival"},
                {"a": "cmd", "cmd": "effect give @s minecraft:resistance 1000000 4 true"},
                {"a": "give", "item": "iron_pickaxe", "count": 1},
                {"a": "select", "item": "iron_pickaxe"},
                {"a": "tp_rel", "d": [2, 0, 1]},
                {"a": "break_rel", "d": [0, 1, 0], "timeout": 600},
            ]},
            {"tick": 5, "expect": [
                {"e": "item_entities",
                 "items": [["spawner", 1]] if expect_drop else [],
                 "forbid": [] if expect_drop else ["spawner"]},
                # 经验球用服务端 execute if entity 判定: 客户端实体同步在低帧率下可能滞后,
                # 造成 OFF 基线偶发 0 个而误判 (判定语义不变: ON 无经验球, OFF 至少 1 个)
                {"e": "cmd_not" if expect_drop else "cmd",
                 "cmd": "execute if entity @e[type=minecraft:experience_orb] run say XP_ORB",
                 "contains": "XP_ORB"},
            ]},
        ],
    }


SPEC_ON = spawner_break_spec("SPWN_BREAK", True)
SPEC_OFF = spawner_break_spec("SPWN_BREAK_OFF", False)
