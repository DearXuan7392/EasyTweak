"""生物破坏 - 末影人搬运方块.

ON  (Disable_Enderman_Pick_Up=true): 末影人不再搬运方块.
OFF (负控): 末影人搬运泥土, 5x5 泥土区域内至少 1 块被移走.

布局: 5x5 泥土地面 + 石制封闭围栏 (四面墙 + 顶盖), 末影人置于中央.
判定 (tick 320): 统计区域内仍为泥土的方块数.
"""
def spec(sid, expect_intact):
    dirt = [{"pos": [x, 0, z], "id": "minecraft:dirt"} for x in range(0, 5) for z in range(0, 5)]
    # 围栏: 四面墙 (y0..3) + 顶盖 (y3), 不含底面, 避免覆盖 y0 的泥土样本
    enclosure = []
    for y in range(0, 4):
        for x in range(-1, 6):
            enclosure += [{"pos": [x, y, -1], "id": "minecraft:stone"},
                          {"pos": [x, y, 5], "id": "minecraft:stone"}]
        for z in range(0, 5):
            enclosure += [{"pos": [-1, y, z], "id": "minecraft:stone"},
                          {"pos": [5, y, z], "id": "minecraft:stone"}]
    for x in range(-1, 6):
        for z in range(-1, 6):
            enclosure.append({"pos": [x, 3, z], "id": "minecraft:stone"})
    return {
        "id": sid, "title": "末影人搬运方块",
        "space": [8, 5, 8],
        "blocks": dirt + enclosure,
        "timeline": [
            {"tick": 0, "actions": [
                {"a": "summon", "type": "enderman", "at": [2, 1, 2],
                 "nbt": '{PersistenceRequired:1b,Tags:["et_ender"]}'},
            ]},
            {"tick": 12, "expect": [{"e": "entities", "type": "enderman", "min": 1}]},
            {"tick": 320, "expect": [
                {"e": "blocks_in", "label": "dirt",
                 "positions": [[x, 0, z] for x in range(0, 5) for z in range(0, 5)],
                 "include": ["minecraft:dirt"],
                 "min": 25 if expect_intact else 0,
                 "max": None if expect_intact else 24},
            ]},
        ],
    }


SPEC_ON = spec("MOB_ENDER", True)
SPEC_OFF = spec("MOB_ENDER_OFF", False)
