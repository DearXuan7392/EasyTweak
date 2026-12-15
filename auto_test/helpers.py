"""EasyTweak auto-test 通用辅助.

各类别文件夹下的 test_*.py 共用. 所有断言均与客户端语言本地化无关:
- say / say_not: 服务端 execute if entity 断言, 输出仅含固定英文标记
- say_items / say_items_not: 通过 nbt Inventory 子列表匹配检查背包持有,
  覆盖热键栏与主背包全部槽位 (不依赖 clear 命令的本地化输出)
"""

P_ = "minecraft:"


def say(selector, marker):
    return {"e": "cmd", "cmd": f"execute if entity {selector} run say {marker}", "contains": marker}


def say_not(selector, marker):
    # 注意: 不能用 dict 解包复用 say(), 否则其中的 "e":"cmd" 会覆盖掉 "cmd_not"
    return {"e": "cmd_not", "cmd": f"execute if entity {selector} run say {marker}", "contains": marker}


def say_items(item, marker):
    return {"e": "cmd",
            "cmd": 'execute if entity @s[nbt={Inventory:[{id:"' + P_ + item + '"}]}] run say ' + marker,
            "contains": marker}


def say_items_not(item, marker):
    return {"e": "cmd_not",
            "cmd": 'execute if entity @s[nbt={Inventory:[{id:"' + P_ + item + '"}]}] run say ' + marker,
            "contains": marker}


def shell(x0, y0, z0, x1, y1, z1, material):
    """实心外壳 (六个面), 内部保持空气."""
    blocks = []
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            for z in range(z0, z1 + 1):
                if x in (x0, x1) or y in (y0, y1) or z in (z0, z1):
                    blocks.append({"pos": [x, y, z], "id": material})
    return blocks


def spawn_grid(entity, tag, n, cols, y=0):
    """网格召唤 NoAI 持久化实体并打标签 (用于统计类掉落测试)."""
    actions = []
    for i in range(n):
        actions.append({
            "a": "summon", "type": entity,
            "at": [(i % cols), y, (i // cols)],
            "nbt": f'{{NoAI:1b,PersistenceRequired:1b,Tags:["{tag}"]}}',
        })
    return actions


def damage_grid(tag, n, dtype="minecraft:generic_kill", by_player=False):
    """对带标签实体批量施加 1000 点伤害."""
    return [{"a": "damage", "tag": tag, "amount": 1000,
             "dtype": dtype, "by_player": by_player} for _ in range(n)]
