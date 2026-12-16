"""生物破坏 - 僵尸破门.

ON  (Disable_Zombie_Break_Door=true): 僵尸不再尝试破门.
OFF (负控): 困难难度下僵尸破门, 木门被破坏消失.

布局: 石屋 (内部净空 2 格, 地板 ry=0, 顶 ry=3), 门占 ry=0..1, ry=2 留出
空气窗, 玩家持抗性站在门内一格 (眼睛与门外僵尸眼睛之间的视线穿过门上方
空气窗; 原版 ClosedDoor 会阻挡视线, 玩家站远或头顶有方块都无法锁定目标).
召唤时写入 CanBreakDoors NBT (原 /summon 不经生成初始化, 僵尸默认不会破门).
僵尸放在门外正对门格处, 锁定玩家后寻路撞门 (困难难度连续接触 240 刻后破门).
破门含寻路/锁定耗时, 判定放宽到 tick 900: 门下半块是否存在.
中途 (tick 300/600) 以玩家攻击重新锁定目标, 防止寻路漂移导致原版基线偶发未破门;
ON 相位由于 mixin 彻底移除破门目标, 该补强不影响其「门完好」判定.
"""
from helpers import shell


def spec(sid, expect_intact):
    room = shell(-2, 0, -2, 2, 3, 2, "minecraft:stone")
    door = [
        {"pos": [0, 0, 2], "id": "minecraft:oak_door[facing=north,half=lower]"},
        {"pos": [0, 1, 2], "id": "minecraft:oak_door[facing=north,half=upper]"},
        {"pos": [0, 2, 2], "id": "minecraft:air"},
        {"pos": [0, 0, 0], "id": "minecraft:stone"},
    ]
    return {
        "id": sid, "title": "僵尸破门",
        "space": [7, 6, 8],
        "blocks": room + door,
        "timeline": [
            {"tick": 0, "actions": [
                {"a": "cmd", "cmd": "time set night"},
                {"a": "cmd", "cmd": "gamemode survival"},
                {"a": "cmd", "cmd": "effect give @s minecraft:resistance 1000000 4 true"},
                {"a": "tp_rel", "d": [0, 1, 1]},
                {"a": "summon", "type": "zombie", "at": [0, 0, 3],
                 "nbt": '{CanBreakDoors:1b,PersistenceRequired:1b,Tags:["et_z"],equipment:{head:{id:"minecraft:netherite_helmet",count:1}}}'},
                {"a": "damage", "tag": "et_z", "amount": 1,
                 "dtype": "minecraft:player_attack", "by_player": True},
            ]},
            {"tick": 12, "expect": [{"e": "entities", "type": "zombie", "min": 1}]},
            # 定时用玩家攻击刷新目标, 避免僵尸寻路漂移后放弃撞门 (OFF 基线偶发失败的来源)
            {"tick": 300, "actions": [{"a": "damage", "tag": "et_z", "amount": 1,
                                       "dtype": "minecraft:player_attack", "by_player": True}]},
            {"tick": 600, "actions": [{"a": "damage", "tag": "et_z", "amount": 1,
                                       "dtype": "minecraft:player_attack", "by_player": True}]},
            {"tick": 900, "expect": [
                {"e": "block", "pos": [0, 0, 2],
                 "id": "minecraft:oak_door" if expect_intact else "minecraft:air"},
            ], "actions": [{"a": "cmd", "cmd": "time set day"}]},
        ],
    }


SPEC_ON = spec("MOB_ZDOOR", True)
SPEC_OFF = spec("MOB_ZDOOR_OFF", False)
