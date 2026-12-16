"""生物破坏 - 末影人搬运方块.

ON  (Disable_Enderman_Pick_Up=true): 末影人不再搬运方块.
OFF (负控): 末影人搬走泥土 (以死亡掉落的泥土物品为证据).

布局: 石制封闭围栏 (四面墙 + 顶盖, 内部净空 3 格), 内部 5x5 石地板, 其上
两圈 5x5 泥土环 (中心 1 格留空), 末影人站在中心空洞中. 原版搬运目标只能
取末影人脚部及以上 3 格内的方块, 站在泥土上永远够不到脚下泥土, 因此泥土
必须环绕在脚部高度.

判定:
  - ON (tick 320): 48 块泥土全部完好.
  - OFF: tick 280 击杀末影人 (携带的泥土随死亡掉落, 末影人放回概率极低
    可忽略), tick 320 断言掉落物中出现泥土.
"""
def spec_common(sid):
    floor = [{"pos": [x, 0, z], "id": "minecraft:stone"}
             for x in range(0, 5) for z in range(0, 5)]
    # 泥土环: ry=1 与 ry=2 两层, 中心 (2,2) 留空供末影人站立
    dirt = []
    for y in (1, 2):
        for x in range(0, 5):
            for z in range(0, 5):
                if (x, z) != (2, 2):
                    dirt.append({"pos": [x, y, z], "id": "minecraft:dirt"})
    # 围栏: 四面墙 (y0..4) + 顶盖 (y4), 内部净空 3 格容纳末影人 (身高 2.9)
    enclosure = []
    for y in range(0, 5):
        for x in range(-1, 6):
            enclosure += [{"pos": [x, y, -1], "id": "minecraft:stone"},
                          {"pos": [x, y, 5], "id": "minecraft:stone"}]
        for z in range(-1, 6):
            enclosure += [{"pos": [-1, y, z], "id": "minecraft:stone"},
                          {"pos": [5, y, z], "id": "minecraft:stone"}]
    for x in range(-1, 6):
        for z in range(-1, 6):
            enclosure.append({"pos": [x, 4, z], "id": "minecraft:stone"})
    dirt_positions = [[b["pos"][0], b["pos"][1], b["pos"][2]] for b in dirt]
    return {
        "id": sid, "title": "末影人搬运方块",
        "space": [8, 5, 8],
        "blocks": floor + dirt + enclosure,
        "dirt_positions": dirt_positions,
    }


SPEC_ON = spec_common("MOB_ENDER")
SPEC_ON["timeline"] = [
    {"tick": 0, "actions": [
        {"a": "summon", "type": "enderman", "at": [2, 1, 2],
         "nbt": '{PersistenceRequired:1b,Tags:["et_ender"]}'},
    ]},
    {"tick": 12, "expect": [{"e": "entities", "type": "enderman", "min": 1}]},
    {"tick": 320, "expect": [
        {"e": "blocks_in", "label": "dirt",
         "positions": SPEC_ON["dirt_positions"],
         "include": ["minecraft:dirt"], "min": 48, "max": None},
    ]},
]
del SPEC_ON["dirt_positions"]

MOVED_ITEM = ("execute if entity @e[type=item,"
              'nbt={Item:{id:"minecraft:dirt"}}] run say MOVED')

SPEC_OFF = spec_common("MOB_ENDER_OFF")
SPEC_OFF["timeline"] = [
    {"tick": 0, "actions": [
        {"a": "summon", "type": "enderman", "at": [2, 1, 2],
         "nbt": '{PersistenceRequired:1b,Tags:["et_ender"]}'},
    ]},
    {"tick": 12, "expect": [{"e": "entities", "type": "enderman", "min": 1}]},
    {"tick": 280, "actions": [{"a": "kill", "type": "enderman"}]},
    {"tick": 320, "expect": [
        {"e": "cmd", "cmd": MOVED_ITEM, "contains": "MOVED"},
    ]},
]
del SPEC_OFF["dirt_positions"]
