"""生物行为 - 苦力怕主动攻击雪傀儡.

ON  (Creeper_Attack_Snow_Golem=true): 苦力怕将雪傀儡视为攻击目标并靠近爆炸.
OFF (负控): 原版苦力怕不攻击雪傀儡.

判定 (tick 400):
  - ON: 苦力怕已爆炸 (ALIVE 不出现), 雪傀儡受伤 (INTACT 不出现)
  - OFF: 苦力怕存活, 雪傀儡满血 (4.0)
"""
def spec_on():
    return {
        "id": "ACT_SNOWGOLEM", "title": "苦力怕攻击雪傀儡",
        "space": [10, 4, 10],
        "blocks": [],
        "timeline": [
            {"tick": 0, "actions": [
                {"a": "summon", "type": "snow_golem", "at": [6, 0, 6],
                 "nbt": '{NoAI:1b,PersistenceRequired:1b,Tags:["et_sg"]}'},
                {"a": "summon", "type": "creeper", "at": [0, 0, 0],
                 "nbt": '{PersistenceRequired:1b,Tags:["et_cr"]}'},
            ]},
            {"tick": 10, "expect": [
                {"e": "entities", "type": "creeper", "min": 1},
                {"e": "entities", "type": "snow_golem", "min": 1},
            ]},
            {"tick": 400, "expect": [
                {"e": "cmd_not", "cmd": "execute if entity @e[type=creeper,tag=et_cr] run say ALIVE",
                 "contains": "ALIVE"},
                {"e": "cmd_not", "cmd": "execute if entity @e[tag=et_sg,nbt={Health:4.0f}] run say INTACT",
                 "contains": "INTACT"},
            ]},
        ],
    }


def spec_off():
    return {
        "id": "ACT_SNOWGOLEM_OFF", "title": "苦力怕不攻击雪傀儡 (负控)",
        "space": [10, 4, 10],
        "blocks": [],
        "timeline": [
            {"tick": 0, "actions": [
                {"a": "summon", "type": "snow_golem", "at": [6, 0, 6],
                 "nbt": '{NoAI:1b,PersistenceRequired:1b,Tags:["et_sg"]}'},
                {"a": "summon", "type": "creeper", "at": [0, 0, 0],
                 "nbt": '{PersistenceRequired:1b,Tags:["et_cr"]}'},
            ]},
            {"tick": 10, "expect": [
                {"e": "entities", "type": "creeper", "min": 1},
                {"e": "entities", "type": "snow_golem", "min": 1},
            ]},
            {"tick": 400, "expect": [
                {"e": "cmd", "cmd": "execute if entity @e[type=creeper,tag=et_cr] run say ALIVE",
                 "contains": "ALIVE"},
                {"e": "cmd", "cmd": "execute if entity @e[tag=et_sg,nbt={Health:4.0f}] run say INTACT",
                 "contains": "INTACT"},
            ]},
        ],
    }


SPEC_ON = spec_on()
SPEC_OFF = spec_off()
