"""生物行为 - 猪灵主世界不转化.

ON  (Disable_Piglin_Zombify=true): 主世界中的猪灵 300 刻后仍是猪灵.
OFF (负控): 原版猪灵 15 秒 (300 刻) 后转化为僵尸猪灵.

判定 (tick 460): 实体类型是否仍为 piglin / 已变为 zombified_piglin.
"""
def piglin_spec(sid, expect_no_zombify):
    return {
        "id": sid, "title": "猪灵主世界转化",
        "space": [10, 4, 10],
        "blocks": [],
        "timeline": [
            {"tick": 0, "actions": [
                {"a": "summon", "type": "piglin", "at": [6, 0, 6],
                 "nbt": '{PersistenceRequired:1b,Tags:["et_pl"]}'},
            ]},
            {"tick": 10, "expect": [{"e": "entities", "type": "piglin", "min": 1}]},
            {"tick": 460, "expect": [
                {"e": "cmd", "cmd": "execute if entity @e[type=piglin,tag=et_pl] run say STILL_PIGLIN",
                 "contains": "STILL_PIGLIN"},
                {"e": "cmd_not",
                 "cmd": "execute if entity @e[type=zombified_piglin,tag=et_pl] run say CONVERTED",
                 "contains": "CONVERTED"},
            ] if expect_no_zombify else [
                {"e": "cmd",
                 "cmd": "execute if entity @e[type=zombified_piglin,tag=et_pl] run say CONVERTED",
                 "contains": "CONVERTED"},
                {"e": "cmd_not",
                 "cmd": "execute if entity @e[type=piglin,tag=et_pl] run say STILL_PIGLIN",
                 "contains": "STILL_PIGLIN"},
            ]},
        ],
    }


SPEC_ON = piglin_spec("ACT_PIGLIN", True)
SPEC_OFF = piglin_spec("ACT_PIGLIN_OFF", False)
