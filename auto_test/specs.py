"""EasyTweak auto-test 聚合层 (兼容旧接口).

测试项目已按类别拆分到各文件夹, 每个类别一个文件夹, 每个测试项目一个
test_*.py 文件, 文件内定义 SPEC_ON / SPEC_OFF (负控相位可省略):

    auto_test/
      mob_griefing/      生物破坏 (苦力怕/恶魂/末影人/僵尸破门)
      game_rule/         游戏规则 (地狱门/耕地/紫水晶/僵尸村民/头颅/地狱恶魂)
      better_spawner/    更好的刷怪笼
      enchantment/       附魔
      stackable_item/    可堆叠物品
      loot_table/        战利品
      mob_activity/      生物行为
      recipes/           配方

本文件保持 run_all.py 使用的 SPECS_ON / SPECS_OFF 接口不变.
"""
import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

from framework import load_specs

SPECS_ON, SPECS_OFF = load_specs(_HERE)
