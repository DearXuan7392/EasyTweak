"""游戏规则 - 实体落在耕地上不再踩踏为泥土.

ON  (Disable_Trample=true): 落下的生物实体不破坏耕地.
OFF (负控): 原版耕地被踩踏为泥土.

布局: 单块耕地, 上方 4 格召唤猪. 原版踩踏要求落下的实体是生物
(FarmlandBlock.fallOn 过滤 LivingEntity), 掉落方块实体不触发踩踏;
且 NoAI 实体不执行 travel (不下落), 因此必须保留 AI 让猪坠落.
判定 (tick 40): 耕地方块 ID (猪落地的瞬间即完成踩踏, 随后走位无影响).
"""
def pig_timeline(final_expect):
    return [
        {"tick": 0, "actions": [
            {"a": "summon", "type": "pig", "at": [0, 4, 0],
             "nbt": '{PersistenceRequired:1b,Tags:["et_pig"]}'},
        ]},
        {"tick": 40, "expect": final_expect},
    ]


SPEC_ON = {
    "id": "RULE_TRAMPLE", "title": "实体落在耕地不踩踏",
    "space": [4, 6, 4],
    "blocks": [{"pos": [0, 0, 0], "id": "minecraft:farmland"}],
    "timeline": pig_timeline([{"e": "block", "pos": [0, 0, 0], "id": "minecraft:farmland"}]),
}

SPEC_OFF = dict(SPEC_ON)
SPEC_OFF["id"] = "RULE_TRAMPLE_OFF"
SPEC_OFF["timeline"] = pig_timeline([{"e": "block", "pos": [0, 0, 0], "id": "minecraft:dirt"}])
