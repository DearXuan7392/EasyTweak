"""游戏规则 - 喂食金苹果后僵尸村民转化时间缩短.

ON  (Fast_Zombie_Villager_Cure=true): 转化时间约 4~10 秒 (80~200 刻).
OFF (负控): 原版转化需 2~5 分钟, tick 300 时仍在僵尸村民状态.

流程: 召唤僵尸村民 + 虚弱效果, 玩家喂金苹果.
判定 (tick 300): 是否已转化为村民 / 是否仍是僵尸村民.
"""
from helpers import say, say_not


def spec(sid, expect_fast):
    return {
        "id": sid, "title": "僵尸村民金苹果转化速度",
        "space": [10, 4, 10],
        "blocks": [],
        "timeline": [
            {"tick": 0, "actions": [
                {"a": "summon", "type": "zombie_villager", "at": [6, 0, 6],
                 "nbt": '{PersistenceRequired:1b,Tags:["et_zv"]}'},
                {"a": "cmd", "cmd": "effect give @e[tag=et_zv] minecraft:weakness 30 0"},
                {"a": "tp_rel", "d": [4, 0, 4]},
                {"a": "give", "item": "golden_apple", "count": 1},
                {"a": "select", "item": "golden_apple"},
                {"a": "interact", "type": "zombie_villager"},
            ]},
            {"tick": 20, "expect": [say("@e[type=zombie_villager,tag=et_zv]", "FEEDING")]},
            {"tick": 300, "expect": [
                say("@e[type=villager]", "CONVERTED"),
                say_not("@e[type=zombie_villager,tag=et_zv]", "STILL"),
            ] if expect_fast else [
                say("@e[type=zombie_villager,tag=et_zv]", "STILL"),
                say_not("@e[type=villager]", "CONVERTED"),
            ]},
        ],
    }


SPEC_ON = spec("RULE_ZVILL", True)
SPEC_OFF = spec("RULE_ZVILL_OFF", False)
