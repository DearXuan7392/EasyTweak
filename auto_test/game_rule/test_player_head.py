"""游戏规则 - 玩家被其他玩家击杀时掉落头颅.

ON  (Drop_Player_Head=true): 玩家死于 player_attack 时死亡地点掉落玩家头颅.
OFF (负控): 不掉落头颅.

流程: 生存模式玩家被 player_attack (来源自己) 击杀, 立即重生.
判定 (tick 15): 死亡地点是否存在 player_head 掉落物.
"""
def spec(sid, expect_head):
    head_cmd = ('execute if entity @e[type=item,'
                'nbt={Item:{id:"minecraft:player_head"}}] run say HEAD')
    return {
        "id": sid, "title": "玩家击杀掉落头颅",
        "space": [4, 4, 4],
        "blocks": [],
        "timeline": [
            {"tick": 0, "actions": [
                {"a": "tp_rel", "d": [2, 0, 2]},
                {"a": "cmd", "cmd": "setworldspawn ~ ~ ~"},
                {"a": "cmd", "cmd": "gamemode survival"},
                {"a": "cmd", "cmd": "damage @s 1000 minecraft:player_attack by @s"},
            ]},
            {"tick": 15, "expect": [
                ({"e": "cmd", "cmd": head_cmd, "contains": "HEAD"} if expect_head
                 else {"e": "cmd_not", "cmd": head_cmd, "contains": "HEAD"}),
            ]},
        ],
    }


SPEC_ON = spec("HEAD_PVP", True)
SPEC_OFF = spec("HEAD_PVP_OFF", False)
