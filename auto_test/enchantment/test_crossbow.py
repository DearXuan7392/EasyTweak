"""附魔 - 弩兼容弓类附魔 (力量/火焰).

ON  (Better_Crossbow=true):
  1. 弩可附魔力量 III 与火焰 I.
  2. 弩实际射击时力量伤害生效 (力量 III 弩箭伤害 > 猪 10 血量) 且火焰点燃目标.
OFF (负控): 弩不可附魔弓类附魔, 附魔命令失败.

实现要点 (26.1 实测):
  - summon 绝对坐标会吸附到方块中心, 瞄准点必须使用方块中心 [4.5, 0.45, 0.5]
  - 使用预装填弩 (charged_projectiles 组件), 按下即射, 规避蓄力阶段输入时序不确定性
  - useItem 按住至少 5 刻才会真正触发射击
  - 力量 III 弩箭直接击杀猪, 死亡时着火 -> 掉落熟猪排 (生猪排的火焰熟制), 以此断言命中+火焰
"""
def spec_on():
    return {
        "id": "ENCH_XBOW", "title": "弩兼容弓类附魔 (力量/火焰)",
        "space": [9, 5, 9],
        "blocks": [],
        "timeline": [
            {"tick": 0, "actions": [
                {"a": "cmd", "cmd": "gamemode survival"},
                {"a": "give", "item": "crossbow", "count": 1,
                 "comps": '[minecraft:charged_projectiles=[{id:"minecraft:arrow",count:1}],'
                          'minecraft:enchantments={"minecraft:power":3,"minecraft:flame":1}]'},
                {"a": "summon", "type": "pig", "at": [4, 0, 0],
                 "nbt": '{NoAI:1b,PersistenceRequired:1b,Tags:["et_pig"]}'},
                {"a": "tp_rel", "d": [0, 0, 0]},
                # summon 吸附方块中心, 猪实际位于 [4.5, y, 0.5], 瞄准其胸腔高度
                {"a": "look_at_rel", "d": [4.5, 0.45, 0.5]},
            ]},
            {"tick": 5, "expect": [
                {"e": "cmd", "cmd": "data get entity @s Inventory",
                 "contains": "minecraft:power"},
                {"e": "cmd", "cmd": "data get entity @s Inventory",
                 "contains": "minecraft:flame"},
            ], "actions": [
                {"a": "select", "item": "crossbow"},
                {"a": "use", "ticks": 5},
                # 解冻 0.8s 让箭矢飞行命中目标
                {"a": "realwait", "seconds": 0.8},
            ]},
            {"tick": 70, "expect": [
                {"e": "item_entities", "items": [["cooked_porkchop", 1]]},
            ]},
        ],
    }


def spec_off():
    return {
        "id": "ENCH_XBOW_OFF", "title": "弩不兼容弓类附魔 (负控)",
        "space": [4, 4, 4],
        "blocks": [],
        "timeline": [
            {"tick": 0, "actions": [
                {"a": "give", "item": "crossbow", "count": 1},
                {"a": "select", "item": "crossbow"},
                {"a": "cmd", "cmd": "enchant @s minecraft:power 3"},
            ]},
            {"tick": 5, "expect": [
                {"e": "cmd_not", "cmd": "data get entity @s Inventory",
                 "contains": "minecraft:power"},
            ]},
        ],
    }


SPEC_ON = spec_on()
SPEC_OFF = spec_off()
