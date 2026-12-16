"""游戏规则 - 禁止蝙蝠自然生成 (Disable_Bat_Spawning).

实现为 BatMixin.checkBatSpawnRules 返回 false, 仅影响"自然生成"路径.

跳过原因: 蝙蝠只在地下黑暗天然洞穴中生成, 超平坦测试世界没有洞穴, 即使
开启 spawn_mobs 并大幅推进刻也无法稳定复现自然生成; /summon 又绕过生成
规则检查 (checkBatSpawnRules), 无法验证本开关. 因无法构造稳定的原版基线,
按约定保留测试文件并输出跳过, 不参与通过/失败判定.

若未来 MCTest 提供直接调用生成规则检查的能力, 可在此处补充 ON/OFF 两相位.
"""
SPEC_ON = {
    "id": "RULE_BAT",
    "title": "禁止蝙蝠自然生成",
    "space": [1, 1, 1],
    "blocks": [],
    "timeline": [],
    "skip": "蝙蝠仅在地底天然洞穴自然生成, 超平坦世界无法稳定复现; /summon 绕过生成规则检查",
}

SPEC_OFF = {
    "id": "RULE_BAT_OFF",
    "title": "禁止蝙蝠自然生成 (基线)",
    "space": [1, 1, 1],
    "blocks": [],
    "timeline": [],
    "skip": "同 ON: 缺少可稳定复现的原版自然生成基线",
}
