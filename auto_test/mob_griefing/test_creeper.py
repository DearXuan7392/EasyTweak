"""生物破坏 - 苦力怕爆炸.

ON  (Disable_Creeper_Griefing=true): 爆炸不再破坏方块, 但仍对生物造成伤害.
OFF (负控): 原版爆炸破坏方块, 证明方块检测方法本身有效.

布局: 7x7 石台, 无 AI 猪与点燃苦力怕置于中央 (NoAI 防止苦力怕走位).
判定 (tick 70):
  - 苦力怕已爆炸消失 (ALIVE 不出现)
  - 猪受到伤害 (UNDAMAGED 不出现)
  - ON: 石块完好; OFF: 苦力怕正下方石块被炸毁 (26.1 爆炸破坏范围有限,
    仅紧邻方块可稳定摧毁, 不能断言远处石块).
"""
from helpers import say_not

UNDAMAGED = "@e[tag=et_pig,nbt={Health:10.0f}]"


def spec(sid, expect_intact):
    platform = [{"pos": [x, 0, z], "id": "minecraft:stone"}
                for x in range(0, 7) for z in range(0, 7)]
    block_checks = ([
        {"e": "block", "pos": [2, 0, 2], "id": "minecraft:stone"},
        {"e": "block", "pos": [3, 0, 3], "id": "minecraft:stone"},
    ] if expect_intact else [
        {"e": "block", "pos": [3, 0, 3], "id": "minecraft:air"},
    ])
    return {
        "id": sid, "title": "苦力怕爆炸方块破坏与生物伤害",
        "space": [9, 5, 9],
        "blocks": platform,
        "timeline": [
            {"tick": 0, "actions": [
                {"a": "summon", "type": "pig", "at": [4, 1, 4],
                 "nbt": '{NoAI:1b,PersistenceRequired:1b,Tags:["et_pig"]}'},
                {"a": "summon", "type": "creeper", "at": [3, 1, 3],
                 "nbt": '{NoAI:1b,ignited:1b,PersistenceRequired:1b,Tags:["et_cr"]}'},
            ]},
            {"tick": 12, "expect": [{"e": "entities", "type": "pig", "min": 1}]},
            {"tick": 70, "expect": [
                say_not("@e[type=creeper,tag=et_cr]", "ALIVE"),
                say_not(UNDAMAGED, "UNDAMAGED"),
            ] + block_checks},
        ],
    }


SPEC_ON = spec("MOB_CREEPER", True)
SPEC_OFF = spec("MOB_CREEPER_OFF", False)
