"""游戏规则 - 地狱传送门不再随机生成僵尸猪灵.

ON  (Disable_Nether_Portal_Spawning_Zombified_Piglin=true): 随机刻不刷猪灵.
OFF (负控): 原版地狱门方块随机刻生成僵尸猪灵.

布局: 6x6 黑曜石门框 + 填充下界传送门方块, random_tick_speed=10000 加速随机刻.
传送门随机刻生成猪灵受 minecraft:spawn_mobs 控制, 测试世界默认关闭, 故 tick 0 显式开启;
框架在每测试结束后恢复. 两侧都开启, 保证 ON 相位能真正验证开关 (否则恒无猪灵).
判定 (tick 401): 传送门 4x4 内是否出现僵尸猪灵.
"""
def spec(sid, expect_piglin):
    frame = []
    for x in range(0, 6):
        frame += [{"pos": [x, 0, 0], "id": "minecraft:obsidian"},
                  {"pos": [x, 5, 0], "id": "minecraft:obsidian"}]
    for y in range(1, 5):
        frame += [{"pos": [0, y, 0], "id": "minecraft:obsidian"},
                  {"pos": [5, y, 0], "id": "minecraft:obsidian"}]
    return {
        "id": sid, "title": "地狱门随机刻刷猪灵",
        "space": [8, 7, 6],
        "blocks": frame,
        "timeline": [
            {"tick": 0, "actions": [
                {"a": "fill_rel", "from": [1, 1, 0], "to": [4, 4, 0],
                 "id": "minecraft:nether_portal[axis=x]"},
                {"a": "gamerule", "rule": "random_tick_speed", "value": 10000},
                {"a": "gamerule", "rule": "minecraft:spawn_mobs", "value": True},
                {"a": "tp_rel", "d": [3, 0, 4]},
            ]},
            {"tick": 1, "expect": [
                {"e": "blocks_in", "label": "portal",
                 "positions": [[x, y, 0] for x in range(1, 5) for y in range(1, 5)],
                 "include": ["minecraft:nether_portal"], "min": 16},
            ]},
            {"tick": 401, "expect": [
                {"e": "entities", "type": "zombified_piglin",
                 "min": 1 if expect_piglin else 0,
                 "max": None if expect_piglin else 0},
            ], "actions": [
                {"a": "fill_rel", "from": [0, 0, 0], "to": [5, 5, 0], "id": "minecraft:air"},
            ]},
        ],
    }


SPEC_ON = spec("RULE_PORTAL", False)
SPEC_OFF = spec("RULE_PORTAL_OFF", True)
