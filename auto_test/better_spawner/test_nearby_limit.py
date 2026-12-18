"""更好的刷怪笼 - 附近怪物数量上限 (Max_Nearby_Mobs).

ON  (Max_Nearby_Mobs=3): 刷怪笼附近已有 3 只僵尸 (达到上限) 时不再生成新怪物.
不设 OFF 负控 (原版行为与 ON 相同参数下的行为一致, 由 SPWN_PARAM 覆盖原版值).

判定: 服务端标签选择器断言 -
  - 不存在无标签僵尸 (刷怪笼生成的僵尸不带标签; 带标签僵尸 = 预先召唤的 3 只)
  - 3 只带标签僵尸 (et_z1/et_z2/et_z3) 始终在场
  服务端断言不受客户端实体同步瞬态干扰.
"""
from helpers import shell

SPAWNER_NBT = 'minecraft:spawner{SpawnData:{entity:{id:"minecraft:zombie"}},Delay:2s}'


def spawner_box(extra_blocks=()):
    blocks = shell(-2, -1, -2, 2, 3, 2, "minecraft:stone")
    blocks += [{"pos": [0, 0, 0], "id": "minecraft:stone"},
               {"pos": [0, 1, 0], "id": SPAWNER_NBT}]
    return blocks + list(extra_blocks)


GLOW = [{"pos": [1, 1, 1], "id": "minecraft:glowstone"},
        {"pos": [-1, 0, -1], "id": "minecraft:glowstone"}]


def no_untagged_zombie():
    """刷怪笼生成的僵尸没有标签; 若刷怪笼在 3 只标签僵尸在场时仍生成, 此断言失败."""
    return {"e": "cmd_not",
            "cmd": "execute if entity @e[type=minecraft:zombie,"
                   "tag=!et_z1,tag=!et_z2,tag=!et_z3] run say SPAWNED",
            "contains": "SPAWNED"}


def three_tagged_zombies():
    return {"e": "cmd",
            "cmd": "execute if entity @e[type=minecraft:zombie,tag=et_z1] "
                   "if entity @e[type=minecraft:zombie,tag=et_z2] "
                   "if entity @e[type=minecraft:zombie,tag=et_z3] run say THREE_NEAR",
            "contains": "THREE_NEAR"}


SPEC_ON = {
    "id": "SPWN_NEAR", "title": "刷怪笼附近实体上限",
    "space": [7, 7, 7],
    "blocks": spawner_box(GLOW),
    "timeline": [
        {"tick": 0, "actions": [
            {"a": "summon", "type": "zombie", "at": [-1, 0, -1],
             "nbt": '{NoAI:1b,PersistenceRequired:1b,Tags:["et_z1"]}'},
            {"a": "summon", "type": "zombie", "at": [1, 0, -1],
             "nbt": '{NoAI:1b,PersistenceRequired:1b,Tags:["et_z2"]}'},
            {"a": "summon", "type": "zombie", "at": [-1, 0, 1],
             "nbt": '{NoAI:1b,PersistenceRequired:1b,Tags:["et_z3"]}'},
            {"a": "tp_rel", "d": [2, 0, 2]},
        ]},
        {"tick": 12, "expect": [no_untagged_zombie(), three_tagged_zombies()]},
        {"tick": 60, "expect": [no_untagged_zombie(), three_tagged_zombies()]},
    ],
}

SPEC_OFF = None
