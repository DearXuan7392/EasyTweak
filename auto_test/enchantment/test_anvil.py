"""附魔 - 铁砧操作花费上限 39 级 (Never_Expensive).

实现为 AnvilMenuMixin / AnvilMenuNeoForgeMixin 把 createResult 中 clamp 上界
由 40 改为 39, 使花费永不超过 39, 不再出现"过于昂贵".

跳过原因: 验证该功能需要构造一笔计算花费 > 39 的铁砧合成, 并读取 AnvilMenu
的内部 cost / 结果槽. 当前 MCTest RPC 无读取菜单 cost 的能力, 合成槽索引与
26.1 花费公式均未在本框架中验证, 无法稳定构造 >39 成本的操作 (低于阈值时
ON/OFF 都会成功, 断言无区分度). 按约定保留测试文件并输出跳过, 不参与判定.

若未来 MCTest 提供菜单状态读取或稳定的 GUI 点击定位, 可在此补充:
  - 给玩家足够经验, 放入两件合并花费 > 39 的物品 (如高 repair_cost 装备);
  - ON: 结果槽有产物 (cost 被 cap 到 39); OFF: 结果槽空 (过于昂贵).
"""
SPEC_ON = {
    "id": "ENCH_ANVIL",
    "title": "铁砧花费上限 39",
    "space": [1, 1, 1],
    "blocks": [],
    "timeline": [],
    "skip": "MCTest 无读取 AnvilMenu.cost 的 RPC, 无法稳定构造花费 >39 的合成操作",
}

SPEC_OFF = {
    "id": "ENCH_ANVIL_OFF",
    "title": "铁砧花费上限 39 (基线)",
    "space": [1, 1, 1],
    "blocks": [],
    "timeline": [],
    "skip": "同 ON: 缺少可稳定构造的高花费铁砧基线",
}
