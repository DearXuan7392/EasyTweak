"""更好的刷怪笼 - 参数自定义.

ON  (Enable=true, 测试参数: Player_Range=4, Max_Nearby=3, Min/Max_Delay=2/3,
     Spawner_Range=2, Spawner_Count=2): 刷怪笼 NBT 应用测试参数并按参数刷怪.
OFF (负控): NBT 保持原版默认值 (16/6/200/800/8/4).

布局: 5x5x7 石制封闭箱体 (顶盖抬高到 ry=5, 给高 2 格的僵尸留出生成净空) + 刷怪笼
(Delay=2s) + 两处萤石阻断天然刷怪干扰. 顶盖过低时 y=2 生成会被 obstruction 拒绝.
判定: tick 0 断言 NBT 六项参数; ON 在 tick 100 断言 1~3 只僵尸生成 (首次延迟 40 刻, 留足窗口).
"""
from helpers import shell

SPAWNER_NBT = 'minecraft:spawner{SpawnData:{entity:{id:"minecraft:zombie"}},Delay:2s}'


def spawner_box(extra_blocks=()):
    blocks = shell(-2, -1, -2, 2, 5, 2, "minecraft:stone")
    blocks += [{"pos": [0, 0, 0], "id": "minecraft:stone"},
               {"pos": [0, 1, 0], "id": SPAWNER_NBT}]
    return blocks + list(extra_blocks)


# ON 相位下刷怪笼绕过光照检查, 箱内放萤石可以阻断天然刷怪对计数断言的干扰
GLOW = [{"pos": [1, 1, 1], "id": "minecraft:glowstone"},
        {"pos": [-1, 0, -1], "id": "minecraft:glowstone"}]

SPEC_ON = {
    "id": "SPWN_PARAM", "title": "刷怪笼参数自定义",
    "space": [7, 7, 7],
    "blocks": spawner_box(GLOW),
    "timeline": [
        {"tick": 0, "expect": [
            {"e": "nbt", "pos": [0, 1, 0], "key": "requiredPlayerRange", "value": 4},
            {"e": "nbt", "pos": [0, 1, 0], "key": "maxNearbyEntities", "value": 3},
            {"e": "nbt", "pos": [0, 1, 0], "key": "minSpawnDelay", "value": 2},
            {"e": "nbt", "pos": [0, 1, 0], "key": "maxSpawnDelay", "value": 3},
            {"e": "nbt", "pos": [0, 1, 0], "key": "spawnCount", "value": 2},
            {"e": "nbt", "pos": [0, 1, 0], "key": "spawnRange", "value": 1},
        ], "actions": [{"a": "tp_rel", "d": [2, 0, 2]}]},
        {"tick": 100, "expect": [{"e": "entities", "type": "zombie", "min": 1, "max": 3}]},
    ],
}

SPEC_OFF = dict(SPEC_ON)
SPEC_OFF["id"] = "SPWN_PARAM_OFF"
SPEC_OFF["timeline"] = [
    {"tick": 0, "expect": [
        {"e": "nbt", "pos": [0, 1, 0], "key": "requiredPlayerRange", "value": 16},
        {"e": "nbt", "pos": [0, 1, 0], "key": "maxNearbyEntities", "value": 6},
        {"e": "nbt", "pos": [0, 1, 0], "key": "minSpawnDelay", "value": 200},
        {"e": "nbt", "pos": [0, 1, 0], "key": "maxSpawnDelay", "value": 800},
        {"e": "nbt", "pos": [0, 1, 0], "key": "spawnCount", "value": 4},
        {"e": "nbt", "pos": [0, 1, 0], "key": "spawnRange", "value": 4},
    ], "actions": [{"a": "tp_rel", "d": [2, 0, 2]}]},
]
