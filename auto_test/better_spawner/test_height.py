"""更好的刷怪笼 - 刷怪高度参数 (Spawner_Height).

源码 BaseSpawnerMixin.easytweak$customSpawnHeight 将生成 y 计算改为
  y = spawnerY + nextInt(height) - height / 2
默认 height=3 偏移 -1..+1 (同原版), 设为 5 时偏移 -2..+2.

跳过原因: 刷怪高度只影响"生成瞬间"的 y, 而生成出的生物会立即受重力落到
箱内地板, 落地后各高度的个体位置重合, 无法从最终坐标反推生成高度; 反向地,
偏移落入实心方块的位置会被生成检查直接取消, 统计存活数量同样不可靠.
现有 RPC 只能读取生成后的实体位置, 无法捕获生成瞬间坐标, 因此无法构造稳定
的 ON/OFF 断言. 按约定保留测试文件并输出跳过, 不参与判定.

若未来 MCTest 能读取实体生成事件或生成瞬间 NBT, 可补充:
  - ON (Spawner_Height=5): 断言出现偏离刷怪笼 >=2 格的生成;
  - OFF (默认 3): 断言生成偏移始终在 ±1 内.
"""
SPEC_ON = {
    "id": "SPWN_HEIGHT",
    "title": "刷怪笼刷怪高度参数",
    "space": [1, 1, 1],
    "blocks": [],
    "timeline": [],
    "skip": "生成高度被重力下落抹平, RPC 无法读取生成瞬间坐标, 无法稳定断言",
}

SPEC_OFF = {
    "id": "SPWN_HEIGHT_OFF",
    "title": "刷怪笼刷怪高度参数 (基线)",
    "space": [1, 1, 1],
    "blocks": [],
    "timeline": [],
    "skip": "同 ON: 缺少可稳定观测的生成高度基线",
}
