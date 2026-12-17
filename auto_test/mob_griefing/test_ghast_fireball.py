"""生物破坏 - 恶魂火球.

ON  (Disable_Ghast_Griefing=true): 火球命中不再破坏方块, 但仍对生物造成伤害.
OFF (负控): 原版火球爆炸破坏方块.

布局: 7x7 石台, 猪 (y+1) 置于火球落点旁侧 (不阻挡火球路径), 恶魂火球自 y+7 垂直
下落命中石台.
判定 (tick 80):
  - 火球已爆炸消失 (ALIVE 不出现)
  - 猪受到伤害 (UNDAMAGED 不出现)
  - ON: 石块完好; OFF: 命中点正下方石块被炸毁 (不再是石头). 火球威力设为 3:
    26.1 爆炸逐格扣减方块抗性 ((抗性+0.3)*0.3), 威力 1 的火球无法摧毁石头,
    威力 3 才能稳定炸毁命中点下方石块 (与苦力怕半径相同).
"""
from helpers import say_not

UNDAMAGED = "@e[tag=et_pig,nbt={Health:10.0f}]"


def spec(sid, expect_intact):
    platform = [{"pos": [x, 0, z], "id": "minecraft:stone"}
                for x in range(0, 7) for z in range(0, 7)]
    block_checks = ([
        {"e": "block", "pos": [3, 0, 3], "id": "minecraft:stone"},
        {"e": "block", "pos": [1, 0, 1], "id": "minecraft:stone"},
    ] if expect_intact else [
        # 爆炸可能在命中点残留短暂火焰, 用 "不再是石头" 判定方块确被摧毁,
        # 避免 fire 占位时把有效基线误判为失败.
        {"e": "block", "pos": [3, 0, 3], "not_id": "minecraft:stone"},
    ])
    return {
        "id": sid, "title": "恶魂火球爆炸方块破坏与生物伤害",
        "space": [9, 8, 9],
        "blocks": platform,
        "timeline": [
            {"tick": 0, "actions": [
                {"a": "summon", "type": "pig", "at": [4, 1, 4],
                 "nbt": '{NoAI:1b,PersistenceRequired:1b,Tags:["et_pig"]}'},
                {"a": "summon", "type": "fireball", "at": [3, 7, 3],
                 "nbt": '{ExplosionPower:3b,Motion:[0.0,-0.45,0.0],Tags:["et_fb"]}'},
            ]},
            {"tick": 12, "expect": [{"e": "entities", "type": "pig", "min": 1}]},
            {"tick": 80, "expect": [
                say_not("@e[type=fireball,tag=et_fb]", "ALIVE"),
                say_not(UNDAMAGED, "UNDAMAGED"),
            ] + block_checks},
        ],
    }


SPEC_ON = spec("MOB_GHAST", True)
SPEC_OFF = spec("MOB_GHAST_OFF", False)
