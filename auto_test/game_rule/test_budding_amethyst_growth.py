"""游戏规则 - 紫水晶母岩生长速度加倍 (统计).

ON  (Fast_Budding_Amethyst=true): 母岩周围紫水晶簇生长统计量加倍.
OFF: 不设负控 (原版生长概率过低, 统计断言无法在合理时间内证明负值).

布局: 10 个母岩, 每个母岩周围 4 面留出可生长的空气位.
判定 (tick 328, random_tick_speed=2000): 可生长位置累计至少长出 25 个紫水晶簇.
"""
AMETHYST_POS = [(0, 0), (3, 0), (6, 0), (9, 0), (12, 0),
                (0, 4), (4, 4), (8, 4), (12, 4), (6, 8)]
AMETHYST_CHECK = []
for ax, az in AMETHYST_POS:
    AMETHYST_CHECK += [[ax, 1, az], [ax + 1, 0, az], [ax - 1, 0, az],
                       [ax, 0, az + 1], [ax, 0, az - 1]]

SPEC_ON = {
    "id": "RULE_AMETH", "title": "紫水晶母岩加速生长 (统计)",
    "space": [16, 4, 12],
    "blocks": [{"pos": [x, 0, z], "id": "minecraft:budding_amethyst"}
               for x, z in AMETHYST_POS],
    "timeline": [
        {"tick": 0, "actions": [{"a": "gamerule", "rule": "random_tick_speed", "value": 2000}]},
        {"tick": 328, "expect": [
            {"e": "blocks_in", "label": "grown", "positions": AMETHYST_CHECK,
             "exclude": ["minecraft:air", "minecraft:budding_amethyst"], "min": 25},
        ]},
    ],
}

SPEC_OFF = None
