"""游戏规则 - 地狱基岩上层 (y >= 128) 不再自然生成恶魂.

ON  (Disable_Ghast_Spawning_Above_Bedrock=true): 高空恶魂被拦截.
OFF (负控): 原版高空自然生成恶魂.

本测试依赖地狱自然生成, 在 tick 0 临时重新开启 minecraft:spawn_mobs
(测试世界默认关闭, 以排除超平坦史莱姆等自然生成的干扰).

流程: 传送到地狱 (8, 140, 8) 实时等待 40 秒.
判定 (tick 320): 附近出现僵尸猪灵 (证明自然生成正常) 且恶魂数量为 0 / >=1.
"""
def spec(sid, expect_blocked):
    return {
        "id": sid, "title": "地狱基岩上层恶魂生成",
        "space": [4, 4, 4],
        "blocks": [],
        "timeline": [
            {"tick": 0, "actions": [
                {"a": "gamerule", "rule": "minecraft:spawn_mobs", "value": True},
                {"a": "tp_dim", "dim": "the_nether", "d": [8, 140, 8]},
                {"a": "realwait", "seconds": 40},
            ]},
            {"tick": 320, "expect": [
                {"e": "entities", "type": "zombified_piglin", "min": 1},
                {"e": "entities", "type": "ghast", "min_y": 128,
                 "min": 0 if expect_blocked else 1},
            ]},
            {"tick": 320, "actions": [
                {"a": "tp_dim", "dim": "overworld", "d": [0, -59, 0]},
            ]},
        ],
    }


SPEC_ON = spec("GHAST_ROOF", True)
SPEC_OFF = spec("GHAST_ROOF_OFF", False)
