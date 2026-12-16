"""更好的刷怪笼 - 取消光照限制.

ON  (Disable_Light_Restriction=true): 强光 (萤石) 下刷怪笼仍生成怪物.
OFF (负控): 原版刷怪笼受光照限制, 强光下不生成.

布局: 封闭箱体 (顶盖抬到 ry=5 留出生成净空) + 两处萤石 + 刷怪笼.
判定: ON 在 tick 100 生成 >=1 只僵尸 (首次延迟 40 刻, 留足窗口); OFF 在 tick 120 仍为 0 只.
"""
from helpers import shell

SPAWNER_NBT = 'minecraft:spawner{SpawnData:{entity:{id:"minecraft:zombie"}},Delay:2s}'


def spawner_box(extra_blocks=()):
    blocks = shell(-2, -1, -2, 2, 5, 2, "minecraft:stone")
    blocks += [{"pos": [0, 0, 0], "id": "minecraft:stone"},
               {"pos": [0, 1, 0], "id": SPAWNER_NBT}]
    return blocks + list(extra_blocks)


SPEC_ON = {
    "id": "SPWN_LIGHT", "title": "刷怪笼无视光照",
    "space": [7, 7, 7],
    "blocks": spawner_box(extra_blocks=[
        {"pos": [1, 1, 1], "id": "minecraft:glowstone"},
        {"pos": [-1, 0, -1], "id": "minecraft:glowstone"},
    ]),
    "timeline": [
        {"tick": 0, "actions": [{"a": "tp_rel", "d": [2, 0, 2]}]},
        {"tick": 100, "expect": [{"e": "entities", "type": "zombie", "min": 1}]},
    ],
}

SPEC_OFF = dict(SPEC_ON)
SPEC_OFF["id"] = "SPWN_LIGHT_OFF"
SPEC_OFF["timeline"] = [
    {"tick": 0, "actions": [{"a": "tp_rel", "d": [2, 0, 2]}]},
    {"tick": 120, "expect": [{"e": "entities", "type": "zombie", "max": 0}]},
]
