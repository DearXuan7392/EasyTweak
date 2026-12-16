"""游戏规则 - 地狱基岩上层 (y >= 128) 不再自然生成恶魂.

[已标记为跳过] 该开关只拦截自然生成 (checkGhastSpawnRules), 而恶魂在整列
高度均匀分布, y>=128 占比极低; 即使把 realwait 改为冻结步进 (step) 快速推进
刻、开启 spawn_mobs、调大 random_tick_speed, 合理时间窗内仍几乎不会自然生成
高空恶魂, ON 断言恒真. /summon 又绕过生成规则检查, 无法验证开关.
按约定保留测试文件并输出跳过. 若未来 MCTest 能触发带 spawn reason 的生成检查,
可恢复下方 timeline 并去掉 skip.

ON  (Disable_Ghast_Spawning_Above_Bedrock=true): 高空恶魂被拦截.
OFF (负控): 召唤一只 y >= 128 的恶魂, 验证判定方法本身可检测到高空恶魂
(原版自然生成的 y 在整列高度均匀分布, 高空占比极低, 短时间窗口无法稳定
出现恶魂, 因此负控不依赖自然生成).

恶魂检测使用服务端选择器断言 (execute if entity ... y=128,dy=127),
客户端实体列表不含高度坐标, 不能使用 min_y 过滤.

本测试依赖地狱自然生成 (ON 相位), 在 tick 0 临时重新开启 minecraft:spawn_mobs
(测试世界默认关闭, 以排除超平坦史莱姆等自然生成的干扰).

ON 流程: 传送到地狱 (8, 140, 8) 实时等待 40 秒.
判定 (tick 320): 附近出现僵尸猪灵 (证明自然生成正常) 且高空无恶魂.
OFF 流程: 传送到地狱后直接召唤恶魂.
判定 (tick 40): 服务端断言存在 y >= 128 的恶魂.
两种相位结束后均返回主世界.
"""
def spec(sid, expect_blocked):
    if expect_blocked:
        timeline = [
            {"tick": 0, "actions": [
                {"a": "gamerule", "rule": "minecraft:spawn_mobs", "value": True},
                {"a": "tp_dim", "dim": "the_nether", "d": [8, 140, 8]},
                {"a": "realwait", "seconds": 40},
            ]},
            {"tick": 320, "expect": [
                {"e": "entities", "type": "zombified_piglin", "min": 1},
                {"e": "cmd_not",
                 "cmd": "execute if entity @e[type=minecraft:ghast,y=128,dy=127] run say GHAST",
                 "contains": "GHAST"},
            ]},
            {"tick": 320, "actions": [
                {"a": "tp_dim", "dim": "overworld", "d": [0, -59, 0]},
            ]},
        ]
    else:
        timeline = [
            {"tick": 0, "actions": [
                {"a": "tp_dim", "dim": "the_nether", "d": [8, 140, 8]},
                {"a": "cmd", "cmd": "execute in minecraft:the_nether run summon minecraft:ghast 8.5 140 8.5"},
            ]},
            {"tick": 40, "expect": [
                {"e": "cmd",
                 "cmd": "execute if entity @e[type=minecraft:ghast,y=128,dy=127] run say GHAST",
                 "contains": "GHAST"},
            ]},
            {"tick": 40, "actions": [
                {"a": "cmd", "cmd": "execute in minecraft:the_nether run kill @e[type=minecraft:ghast]"},
                {"a": "tp_dim", "dim": "overworld", "d": [0, -59, 0]},
            ]},
        ]
    return {
        "id": sid, "title": "地狱基岩上层恶魂生成",
        "space": [4, 4, 4],
        "blocks": [],
        "timeline": timeline,
        "skip": "恶魂 y>=128 自然生成概率极低, 短窗口 ON 断言恒真; /summon 绕过生成规则检查",
    }


SPEC_ON = spec("GHAST_ROOF", True)
SPEC_OFF = spec("GHAST_ROOF_OFF", False)
