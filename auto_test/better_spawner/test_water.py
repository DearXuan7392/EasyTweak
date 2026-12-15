"""更好的刷怪笼 - 取消流体限制 (水中生成).

ON  (Disable_Fluid_Restriction=true): 水中刷怪笼仍生成怪物.
OFF (负控): 原版刷怪笼在液体中不生成.

布局: 9x9x3 水体, 中央刷怪笼浸没水中, 玩家立于 2 格内 (Player_Range=4 激活范围).
判定: ON 在 tick 60 生成 >=1 只僵尸; OFF 在 tick 120 仍为 0 只.
"""
def water_spec(sid, expect_spawn):
    water_fills = [{"a": "fill_rel", "from": [-4, y, -4], "to": [4, y, 4],
                    "id": "minecraft:water"} for y in (0, 1, 2)]
    tick_end = 60 if expect_spawn else 120
    return {
        "id": sid, "title": "刷怪笼水中生成",
        "space": [12, 6, 12],
        "blocks": [],
        "timeline": [
            {"tick": 0, "actions": water_fills + [
                # 水填满后再放刷怪笼, 否则 fill water 会覆盖刷怪笼方块
                {"a": "setblock_rel", "d": [0, 1, 0],
                 "id": 'minecraft:spawner{SpawnData:{entity:{id:"minecraft:zombie"}},Delay:2s}'},
                # 玩家必须在激活范围内 (Player_Range=4, 对角 3 格超限, 2 格内有效)
                {"a": "tp_rel", "d": [2, 0, 2]}]},
            {"tick": tick_end, "expect": [
                {"e": "entities", "type": "zombie",
                 "min": 1 if expect_spawn else 0,
                 "max": None if expect_spawn else 0},
            ], "actions": [
                {"a": "fill_rel", "from": [-4, 0, -4], "to": [4, 3, 4], "id": "minecraft:air"},
            ]},
        ],
    }


SPEC_ON = water_spec("SPWN_WATER", True)
SPEC_OFF = water_spec("SPWN_WATER_OFF", False)
