"""生物破坏 - 僵尸破门.

ON  (Disable_Zombie_Break_Door=true): 僵尸不再尝试破门.
OFF (负控): 困难难度下僵尸破门, 木门被破坏消失.

布局: 石屋 + 北向木门, 玩家持抗性在屋内 (僵尸以玩家为目标).
判定 (tick 520): 门下半块是否存在.
"""
from helpers import shell


def spec(sid, expect_intact):
    room = shell(-2, 0, -2, 2, 2, 2, "minecraft:stone")
    door = [
        {"pos": [0, 0, 2], "id": "minecraft:oak_door[facing=north,half=lower]"},
        {"pos": [0, 1, 2], "id": "minecraft:oak_door[facing=north,half=upper]"},
        {"pos": [0, 2, 2], "id": "minecraft:air"},
        {"pos": [0, 0, 0], "id": "minecraft:stone"},
    ]
    return {
        "id": sid, "title": "僵尸破门",
        "space": [7, 5, 8],
        "blocks": room + door,
        "timeline": [
            {"tick": 0, "actions": [
                {"a": "cmd", "cmd": "time set night"},
                {"a": "cmd", "cmd": "gamemode survival"},
                {"a": "cmd", "cmd": "effect give @s minecraft:resistance 1000000 4 true"},
                {"a": "tp_rel", "d": [0, 1, 0]},
                {"a": "summon", "type": "zombie", "at": [0, 0, 4],
                 "nbt": '{PersistenceRequired:1b,Tags:["et_z"],equipment:{head:{id:"minecraft:netherite_helmet",count:1}}}'},
            ]},
            {"tick": 12, "expect": [{"e": "entities", "type": "zombie", "min": 1}]},
            {"tick": 520, "expect": [
                {"e": "block", "pos": [0, 0, 2],
                 "id": "minecraft:oak_door" if expect_intact else "minecraft:air"},
            ], "actions": [{"a": "cmd", "cmd": "time set day"}]},
        ],
    }


SPEC_ON = spec("MOB_ZDOOR", True)
SPEC_OFF = spec("MOB_ZDOOR_OFF", False)
