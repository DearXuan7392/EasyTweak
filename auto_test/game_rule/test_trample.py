"""游戏规则 - 实体落在耕地上不再踩踏为泥土.

ON  (Disable_Trample=true): 落沙实体不破坏耕地.
OFF (负控): 原版耕地被踩踏为泥土.

布局: 单块耕地, 上方 4 格召唤下落沙方块.
判定 (tick 40): 耕地方块 ID.
"""
SPEC_ON = {
    "id": "RULE_TRAMPLE", "title": "实体落在耕地不踩踏",
    "space": [4, 6, 4],
    "blocks": [{"pos": [0, 0, 0], "id": "minecraft:farmland"}],
    "timeline": [
        {"tick": 0, "actions": [
            {"a": "summon", "type": "falling_block", "at": [0, 4, 0],
             "nbt": '{BlockState:{Name:"minecraft:sand"}}'},
        ]},
        {"tick": 40, "expect": [{"e": "block", "pos": [0, 0, 0], "id": "minecraft:farmland"}]},
    ],
}

SPEC_OFF = dict(SPEC_ON)
SPEC_OFF["id"] = "RULE_TRAMPLE_OFF"
SPEC_OFF["timeline"] = [
    {"tick": 0, "actions": SPEC_ON["timeline"][0]["actions"]},
    {"tick": 40, "expect": [{"e": "block", "pos": [0, 0, 0], "id": "minecraft:dirt"}]},
]
