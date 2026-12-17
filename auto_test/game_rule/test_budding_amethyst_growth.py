"""游戏规则 - 紫水晶母岩生长速度加倍 (统计).

ON  (Fast_Budding_Amethyst=true): 原版 1/5 随机门限放宽为 2/5, 速率约 2 倍.
OFF: 不设负控 (原版生长概率过低, 统计断言无法在合理时间内证明负值).

布局: 10 个母岩, 每个母岩周围 4 面 + 顶面留出可生长的空气位.
判定 (tick 40, random_tick_speed=2000): 50 个可生长位置中长出的数量落在
31..44 区间. 期望值: 2x 约 38, 原版 1x 约 26, 旧实现 5x 约 49,
区间可区分实现是否真正为 2 倍速 (2026-12-17 双端实测通过).
"""
AMETHYST_POS = [(0, 0), (3, 0), (6, 0), (9, 0), (12, 0),
                (0, 4), (4, 4), (8, 4), (12, 4), (6, 8)]
AMETHYST_CHECK = []
for ax, az in AMETHYST_POS:
    AMETHYST_CHECK += [[ax, 1, az], [ax + 1, 0, az], [ax - 1, 0, az],
                       [ax, 0, az + 1], [ax, 0, az - 1]]

SPEC_ON = {
    "id": "RULE_AMETH", "title": "紫水晶母岩 2 倍速生长 (统计)",
    "space": [16, 4, 12],
    "blocks": [{"pos": [x, 0, z], "id": "minecraft:budding_amethyst"}
               for x, z in AMETHYST_POS],
    "timeline": [
        {"tick": 0, "actions": [{"a": "gamerule", "rule": "random_tick_speed", "value": 2000}]},
        {"tick": 40, "expect": [
            {"e": "blocks_in", "label": "grown", "positions": AMETHYST_CHECK,
             "exclude": ["minecraft:air", "minecraft:budding_amethyst"], "min": 31, "max": 44},
        ]},
    ],
}

SPEC_OFF = None