"""附魔 - 真正无限.

ON  (Real_Infinity=true):
  1. 无限弓在背包无箭时也能射出箭 (服务端补箭不消耗).
  2. 特殊箭矢 (药水箭) 射出后不被消耗.
OFF (负控): 药水箭射出后被消耗 (原版).

判定:
  - 射击后存在箭实体 (SHOT / SHOT2)
  - ON: 第一次射击后背包无普通箭; 第二次射击 (药水箭) 后药水箭仍在背包
  - OFF: 药水箭被消耗 (不在背包)
"""
from helpers import say, say_items, say_items_not

SPEC_ON = {
    "id": "ENCH_INFIN", "title": "真正无限 (无箭可射/特殊箭不消耗)",
    "space": [4, 4, 4],
    "blocks": [],
    "timeline": [
        {"tick": 0, "actions": [
            {"a": "cmd", "cmd": "gamemode survival"},
            {"a": "give", "item": "bow", "count": 1,
             "comps": '[minecraft:enchantments={"minecraft:infinity":1}]'},
            {"a": "select", "item": "bow"},
            {"a": "use", "ticks": 25},
        ]},
        {"tick": 30, "expect": [
            say("@e[type=arrow]", "SHOT"),
            say_items_not("arrow", "ARROW_LEFT"),
        ]},
        {"tick": 32, "actions": [
            {"a": "kill", "type": "arrow"},
            {"a": "give", "item": "tipped_arrow", "count": 1},
            {"a": "use", "ticks": 25},
        ]},
        {"tick": 60, "expect": [
            say("@e[type=arrow]", "SHOT2"),
            say_items("tipped_arrow", "TIPPED_LEFT"),
        ]},
    ],
}

SPEC_OFF = dict(SPEC_ON)
SPEC_OFF["id"] = "ENCH_INFIN_OFF"
SPEC_OFF["timeline"] = [
    {"tick": 0, "actions": [
        {"a": "cmd", "cmd": "gamemode survival"},
        {"a": "give", "item": "bow", "count": 1,
         "comps": '[minecraft:enchantments={"minecraft:infinity":1}]'},
        {"a": "give", "item": "tipped_arrow", "count": 1},
        {"a": "select", "item": "bow"},
        {"a": "use", "ticks": 25},
    ]},
    {"tick": 30, "expect": [
        say("@e[type=arrow]", "SHOT"),
        say_items_not("tipped_arrow", "TIPPED_LEFT"),
    ]},
]
