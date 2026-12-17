"""EasyTweak 自动化测试主脚本 (原版基线 + 修复 配对判定, 配置级并发).

EasyTweak 在启动时一次性从 config/easytweak.yaml 读取配置, 运行中修改不影响已启动的
客户端. 因此每个功能用独立配置单独测试: 启动前写好该功能的配置, 启动并等待客户端就绪
后即可把配置改成下一项、启动下一个客户端. 所有客户端并发跑各自的测试.

并发模型 (两级, 相互独立):
  - 配置并发 (--concurrency, 默认 4): 同时最多 N 个配置组在跑 (每组一个客户端实例/平台).
  - 平台并发 (默认开启, --no-platform-parallel 关闭): 每个配置组同时启动 fabric + neoforge
    两个客户端. 关闭时按 --loader 顺序逐个平台跑.
  举例: 配置并发 4 + 平台并发开启 -> 后台同时最多 8 个客户端.

启动操作全局串行 (由 launch_lock 保护 "写配置 -> 启动 -> 等就绪"), 因为同一平台的所有
客户端共享同一个配置文件路径; 一旦客户端就绪, 配置已冻结在内存, 后续改写配置文件不
影响它, 此时即可改配置启动下一个客户端. 运行的客户端之间靠不同端口/日志/世界名隔离.

每个测试按两个相位判定, 只有两相位都成立才算通过:
  - OFF 基线: 全关配置, 验证原版行为确实存在. 所有 OFF 测试合并到一组一次性跑完.
  - ON  修复: 只开启该测试对应的功能, 验证修改生效.

用法:
    python run_all.py                              # 配置并发 4, 双平台并发, 全部分组
    python run_all.py --concurrency 2              # 配置并发 2
    python run_all.py --no-platform-parallel       # 关闭平台并发 (双平台改为顺序)
    python run_all.py --loader neoforge            # 只跑 neoforge
    python run_all.py --only MOB_CREEPER           # 只跑指定测试 (自动含基线侧)
    python run_all.py --cat mob_griefing           # 只跑指定类别
    python run_all.py --file mob_griefing/test_creeper.py

游戏通过项目 gradlew.bat 启动, MCTest 端口按实例动态分配 (见 BASE_PORTS).
启动前强制 options.txt 使用 vulkan 图形后端 (本机 OpenGL 会原生崩溃).
全部相位结束后恢复默认配置文件.
"""
import argparse
import datetime
import glob
import itertools
import os
import socket
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

import framework as fw

if os.name == "nt":
    try:
        sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)
        sys.stderr.reconfigure(encoding="utf-8", line_buffering=True)
    except Exception:
        pass

ROOT = os.path.dirname(fw.HERE)
# 端口按平台分段分配, 每个客户端实例取一个未占用的端口, 避免并发冲突 (MCTest 读 MCTEST_PORT)
BASE_PORTS = {"fabric": 25700, "neoforge": 25800}
PORT_STEP = 2
PORT_RANGE = 200
STARTUP_TIMEOUT = 300

# 全局串行锁: 保护 "写配置 -> 启动客户端 -> 等待就绪" 这一段, 确保每个客户端启动时
# 磁盘上的配置正是它应有的配置. 客户端就绪后配置已冻结, 不必再持有该锁.
launch_lock = threading.Lock()
# 端口分配锁 + 记录本轮已分配端口
_port_lock = threading.Lock()
_used_ports = set()


# 各配置项默认值 (ModConfig.java), 基线相位与测试结束后恢复
DEFAULT_CFG = {
    "MobGriefing": {"Disable_Enderman_Pick_Up": False, "Disable_Creeper_Griefing": False,
                    "Disable_Ghast_Griefing": False, "Disable_Zombie_Break_Door": False},
    "GameRule": {"Disable_Nether_Portal_Spawning_Zombified_Piglin": False,
                 "Disable_Bat_Spawning": False, "Disable_Ghast_Spawning_Above_Bedrock": False,
                 "Disable_Trample": False, "Drop_Player_Head": False,
                 "Fast_Budding_Amethyst": False, "Superb_Medical_Skill": False},
    "BetterSpawner": {"Drop_Spawner_Itself": False, "No_Experience": False,
                      "Mob_Drop_Spawn_Egg": False, "Egg_Swap_Drop_Original": False,
                      "Player_Range": 16, "Max_Nearby": 6,
                      "Min_Delay": 200, "Max_Delay": 800, "Spawner_Range": 8,
                      "Spawner_Height": 3, "Spawner_Count": 4,
                      "Disable_Light_Restriction": False, "Disable_Fluid_Restriction": False},
    "Enchantment": {"Disable_Enchantments_Conflict": False, "Real_Infinity": False,
                    "Better_Crossbow": False, "Never_Expensive": False, "Better_Mending": False},
    "StackableItem": {"Potions": 1, "Snowball": 16, "Bed": 1},
    "LootTable": {"Always_Drop_Blaze_Rod": False, "Wither_Skeleton_Drop_Skull": False,
                  "Mineable_Budding_Amethyst": False},
    "MobActivity": {"Disable_Piglin_Zombify": False, "Creeper_Attack_Snow_Golem": False},
    "Recipes": {"Enchanted_Golden_Apple": False, "Budding_Amethyst": False},
}

# 每个 ON 测试文件需要开启的配置项 (相对默认值的覆盖). key 为 spec 的 "_file".
# 这样每个功能测试时都只开启它自己需要的功能, 避免功能间相互干扰.
FEATURE_OVERRIDES = {
    # 生物破坏
    "mob_griefing/test_creeper.py": {"MobGriefing": {"Disable_Creeper_Griefing": True}},
    "mob_griefing/test_enderman.py": {"MobGriefing": {"Disable_Enderman_Pick_Up": True}},
    "mob_griefing/test_ghast_fireball.py": {"MobGriefing": {"Disable_Ghast_Griefing": True}},
    "mob_griefing/test_zombie_door.py": {"MobGriefing": {"Disable_Zombie_Break_Door": True}},
    # 游戏规则
    "game_rule/test_portal_piglin.py": {"GameRule": {"Disable_Nether_Portal_Spawning_Zombified_Piglin": True}},
    "game_rule/test_bat.py": {"GameRule": {"Disable_Bat_Spawning": True}},
    "game_rule/test_ghast_roof.py": {"GameRule": {"Disable_Ghast_Spawning_Above_Bedrock": True}},
    "game_rule/test_trample.py": {"GameRule": {"Disable_Trample": True}},
    "game_rule/test_player_head.py": {"GameRule": {"Drop_Player_Head": True}},
    "game_rule/test_budding_amethyst_growth.py": {"GameRule": {"Fast_Budding_Amethyst": True}},
    "game_rule/test_zombie_villager.py": {"GameRule": {"Superb_Medical_Skill": True}},
    # 刷怪笼
    "better_spawner/test_break_drop.py": {"BetterSpawner": {"Drop_Spawner_Itself": True, "No_Experience": True}},
    "better_spawner/test_egg_swap.py": {"BetterSpawner": {"Egg_Swap_Drop_Original": True}},
    "better_spawner/test_height.py": {"BetterSpawner": {"Spawner_Height": 5}},
    "better_spawner/test_light.py": {"BetterSpawner": {"Disable_Light_Restriction": True}},
    "better_spawner/test_looting_egg.py": {"BetterSpawner": {"Mob_Drop_Spawn_Egg": True}},
    "better_spawner/test_nearby_limit.py": {"BetterSpawner": {"Max_Nearby": 3}},
    "better_spawner/test_params.py": {"BetterSpawner": {
        "Player_Range": 4, "Max_Nearby": 3, "Min_Delay": 2, "Max_Delay": 3,
        "Spawner_Range": 2, "Spawner_Count": 2, "Disable_Light_Restriction": True}},
    "better_spawner/test_water.py": {"BetterSpawner": {
        "Disable_Fluid_Restriction": True, "Disable_Light_Restriction": True}},
    # 附魔
    "enchantment/test_anvil.py": {"Enchantment": {"Never_Expensive": True}},
    "enchantment/test_conflict.py": {"Enchantment": {"Disable_Enchantments_Conflict": True}},
    "enchantment/test_crossbow.py": {"Enchantment": {"Better_Crossbow": True}},
    "enchantment/test_infinity.py": {"Enchantment": {"Real_Infinity": True}},
    "enchantment/test_mending.py": {"Enchantment": {"Better_Mending": True}},
    # 可堆叠物品
    "stackable_item/test_stack.py": {"StackableItem": {"Potions": 16, "Snowball": 64, "Bed": 8}},
    # 战利品
    "loot_table/test_blaze_rod.py": {"LootTable": {"Always_Drop_Blaze_Rod": True}},
    "loot_table/test_budding_amethyst_mine.py": {"LootTable": {"Mineable_Budding_Amethyst": True}},
    "loot_table/test_wither_skull.py": {"LootTable": {"Wither_Skeleton_Drop_Skull": True}},
    # 生物行为
    "mob_activity/test_piglin.py": {"MobActivity": {"Disable_Piglin_Zombify": True}},
    "mob_activity/test_snow_golem.py": {"MobActivity": {"Creeper_Attack_Snow_Golem": True}},
    # 配方
    "recipes/test_budding_amethyst.py": {"Recipes": {"Budding_Amethyst": True}},
    "recipes/test_enchanted_golden_apple.py": {"Recipes": {"Enchanted_Golden_Apple": True}},
}


def apply_override(override):
    """在默认配置上应用覆盖, 返回一份新的完整配置."""
    cfg = {cat: dict(entries) for cat, entries in DEFAULT_CFG.items()}
    for cat, entries in (override or {}).items():
        cfg.setdefault(cat, {}).update(entries)
    return cfg


def yaml_text(cfg):
    lines = ["# EasyTweak Configuration File (auto_test phase)", ""]
    for cat, entries in cfg.items():
        lines.append(f"{cat}:")
        for k, v in entries.items():
            if isinstance(v, bool):
                lines.append(f"  {k}: {str(v).lower()}")
            else:
                lines.append(f"  {k}: {v}")
        lines.append("")
    return "\n".join(lines)


def write_config(loader, cfg):
    path = os.path.join(ROOT, loader, "runs", "client", "config", "easytweak.yaml")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(yaml_text(cfg))
    return path


def ensure_vulkan(loader):
    """启动前写入 options.txt: Vulkan 后端 + 静音/低帧率/短视距, 降低多客户端并行的资源占用."""
    path = os.path.join(ROOT, loader, "runs", "client", "options.txt")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    lines = []
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            lines = f.read().splitlines()
    keys = {
        "preferredGraphicsBackend": '"vulkan"',
        "startedCleanly": "true",
        "soundCategory_master": "0.0",
        "enableVsync": "false",
        "maxFps": "10",
        "graphicsPreset": '"custom"',
        "renderDistance": "4",
        "simulationDistance": "4",
    }
    seen = set()
    out = []
    for line in lines:
        k = line.split(":", 1)[0]
        if k in keys:
            out.append(f"{k}:{keys[k]}")
            seen.add(k)
        else:
            out.append(line)
    if not seen:
        out.insert(0, "version:5023")
    for k, v in keys.items():
        if k not in seen:
            out.append(f"{k}:{v}")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")


def port_open(port, timeout=1.0):
    try:
        with socket.create_connection(("127.0.0.1", port), timeout=timeout):
            return True
    except OSError:
        return False


def allocate_port(loader):
    """为本客户端实例分配一个当前未占用的端口 (线程安全)."""
    with _port_lock:
        base = BASE_PORTS[loader]
        for i in range(PORT_RANGE):
            port = base + i * PORT_STEP
            if port in _used_ports or port_open(port):
                continue
            _used_ports.add(port)
            return port
    raise RuntimeError(f"{loader} 无可用端口 ({base} 起 {PORT_RANGE} 个)")


def wait_ports_closed(ports, timeout_s=120):
    start = time.time()
    while time.time() - start < timeout_s:
        if not any(port_open(p) for p in ports):
            return True
        time.sleep(2)
    return False


def kill_tree(proc):
    try:
        subprocess.run(["taskkill", "/PID", str(proc.pid), "/T", "/F"],
                       capture_output=True, timeout=30)
    except Exception:
        proc.kill()


def _tail(path, n):
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            return f.read().splitlines()[-n:]
    except OSError:
        return None


def print_crash_logs(loader, log_name):
    print(f"\n########## {loader} 崩溃/退出日志 ##########")
    glog = os.path.join(ROOT, "build", "mctest-logs", log_name)
    t = _tail(glog, 60)
    if t:
        print(f"--- gradle 日志尾部: {glog} ---")
        print("\n".join(t))
    gdir = os.path.join(ROOT, loader, "runs", "client")
    reports = sorted(glob.glob(os.path.join(gdir, "crash-reports", "*.txt")),
                     key=os.path.getmtime)
    if reports:
        p = reports[-1]
        print(f"--- 崩溃报告: {p} ---")
        try:
            with open(p, encoding="utf-8", errors="replace") as f:
                print("\n".join(f.read().splitlines()[:80]))
        except OSError:
            pass
    t = _tail(os.path.join(gdir, "logs", "latest.log"), 80)
    if t:
        print("--- 游戏 latest.log 尾部 ---")
        print("\n".join(t))
    print(f"########## {loader} 日志结束 ##########\n")


def wait_launch(loader, proc, port, log_name, timeout_s=STARTUP_TIMEOUT):
    start = time.time()
    last_state = None
    url = f"ws://127.0.0.1:{port}/"
    while time.time() - start < timeout_s:
        rc = proc.poll()
        if rc is not None:
            raise RuntimeError(f"游戏进程在启动阶段退出 (exit={rc})，判定为启动崩溃")
        mc = None
        try:
            mc = fw.MC(url=url, timeout=8)
            st = mc.call("status")
            if st.get("ready") and st.get("state") in ("title", "in-world"):
                mc.ws.settimeout(400)
                return mc
            last_state = st.get("state")
            mc.close()
        except Exception as e:
            last_state = str(e)
            if mc:
                mc.close()
        time.sleep(2)
    raise RuntimeError(f"启动超时：{timeout_s}s 内未就绪 (最后状态: {last_state})")


def launch_game(loader, port, log_name):
    ensure_vulkan(loader)
    logdir = os.path.join(ROOT, "build", "mctest-logs")
    os.makedirs(logdir, exist_ok=True)
    gradlew = os.path.join(ROOT, "gradlew.bat")
    if not os.path.exists(gradlew):
        raise RuntimeError(f"未找到 gradlew: {gradlew}")
    env = os.environ.copy()
    env["MCTEST_PORT"] = str(port)
    logf = open(os.path.join(logdir, log_name), "w", encoding="utf-8")
    print(f"[game] 启动 gradlew :{loader}:runClient (端口 {port}, 日志 {log_name}) ...")
    proc = subprocess.Popen(
        ["cmd", "/c", gradlew, f":{loader}:runClient", "--console=plain"],
        cwd=ROOT, env=env, stdout=logf, stderr=logf)
    try:
        mc = wait_launch(loader, proc, port, log_name)
    except Exception:
        logf.close()
        kill_tree(proc)
        print_crash_logs(loader, log_name)
        raise
    return mc, proc, logf


def shutdown_game(mc, proc, logf, loader, port):
    pid = None
    try:
        pid = mc.call("status").get("pid")
    except Exception:
        pass
    try:
        mc.quit()
    except Exception:
        pass
    mc.close()
    if proc is not None:
        try:
            proc.wait(timeout=240)
        except subprocess.TimeoutExpired:
            kill_tree(proc)
    if logf:
        try:
            logf.close()
        except Exception:
            pass
    if not wait_ports_closed([port], 120) and pid:
        subprocess.run(["taskkill", "/PID", str(pid), "/T", "/F"], capture_output=True)
        wait_ports_closed([port], 30)
    print(f"[game] {loader} 客户端已关闭 (端口 {port})")


def run_instance(loader, cfg, specs, world_name, quiet, tag):
    """启动单个客户端实例、跑一组测试、关闭. 返回该实例的 Runner.

    写配置与启动在 launch_lock 内串行完成; 一旦客户端就绪即释放锁, 配置已冻结,
    之后并行运行的客户端不会因配置文件被改写而受影响.
    """
    port = allocate_port(loader)
    log_name = f"auto_test_{tag}.log"
    with launch_lock:
        path = write_config(loader, cfg)
        print(f"[config] 已写入 {path}  ({tag})")
        mc, proc, logf = launch_game(loader, port, log_name)
    runner = None
    try:
        base_y, grass_y = fw.setup_world(mc, world_name)
        print(f"[{tag}] grass_y={grass_y} base_y={base_y}")
        mc.unfreeze()
        runner = fw.Runner(mc, base_y, loader=loader, quiet=quiet)
        try:
            runner.run_all(specs)
        finally:
            try:
                mc.unfreeze()
            except Exception:
                pass
        if runner.game_lost:
            print(f"[{tag}] 游戏中途退出: {runner.game_lost}")
            print_crash_logs(loader, log_name)
    except fw.GameLostError as e:
        print(f"[{tag}] 客户端连接中断: {e}")
        print_crash_logs(loader, log_name)
    except Exception as e:  # noqa
        print(f"[{tag}] 运行异常: {e}")
        print_crash_logs(loader, log_name)
    finally:
        shutdown_game(mc, proc, logf, loader, port)
    return runner


def _sum_state(summary):
    if summary is None:
        return "missing"
    if summary.get("skipped"):
        return "skipped"
    if summary.get("failed", -1) == -1:
        return "error"
    if summary.get("failed", 0) > 0:
        return "fail"
    if summary.get("checks", 0) == 0:
        return "error"
    return "pass"


def build_pairs(on_list, off_list, on_runners, off_runners):
    """按测试文件配对 ON/OFF 结果, 保持 ON 列表顺序.

    on_runners/off_runners 为该 loader 下所有配置组产生的 Runner 列表, 结果按 id 汇总.
    """
    off_file = {s["id"]: s.get("_file", s["id"]) for s in off_list}
    on_file = {s["id"]: s.get("_file", s["id"]) for s in on_list}
    off_res, on_res = {}, {}
    for runner in off_runners:
        if runner:
            for r in runner.test_summary:
                off_res[off_file.get(r["id"], r["id"])] = r
    for runner in on_runners:
        if runner:
            for r in runner.test_summary:
                on_res[on_file.get(r["id"], r["id"])] = r

    ordered = []
    seen = set()
    for s in on_list:
        f = s.get("_file", s["id"])
        if f not in seen:
            seen.add(f)
            ordered.append((f, s["id"], s.get("title", "")))
    for s in off_list:
        f = s.get("_file", s["id"])
        if f not in seen:
            seen.add(f)
            ordered.append((f, s["id"], s.get("title", "")))

    pairs = []
    for f, sid, title in ordered:
        pairs.append({
            "id": sid, "title": title,
            "on": on_res.get(f), "off": off_res.get(f),
            "on_has_spec": f in set(on_file.values()),
            "off_has_spec": f in set(off_file.values()),
        })
    return pairs


def verdict(pair):
    """返回 (状态, 说明): 基线有效且修复生效才成功."""
    on, off = pair["on"], pair["off"]
    on_st, off_st = _sum_state(on), _sum_state(off)
    if on_st == "skipped" or off_st == "skipped":
        return "skipped", "跳过 (无法稳定自动化)"
    if pair["off_has_spec"] and off_st in ("missing", "error"):
        return "fail", "基线未执行/异常"
    if on_st in ("missing", "error"):
        return "fail", "修复相位未执行/异常"
    if pair["off_has_spec"] and off_st != "pass":
        return "fail", "基线异常 (原版行为不符预期)"
    if on_st != "pass":
        return "fail", "修复未生效"
    if pair["off_has_spec"]:
        return "pass", "通过 (原版基线有效 + 修改生效)"
    return "pass", "通过 (仅修复相位, 无基线)"


def print_paired(label, pairs, on_runners, off_runners):
    print(f"\n================ {label} 配对判定 ================")
    print(f"{'测试ID':<16}{'原版基线':<11}{'修改后':<11}{'判定'}")
    print("-" * 72)
    marks = {"pass": "OK 通过", "fail": "XX 失败", "skipped": "-- 跳过",
             "error": "!! 异常", "missing": "?? 未跑"}
    all_ok = True
    for pair in pairs:
        on_st, off_st = _sum_state(pair["on"]), _sum_state(pair["off"])
        off_cell = marks.get(off_st, off_st) if pair["off_has_spec"] else "无基线"
        on_cell = marks.get(on_st, on_st) if pair["on_has_spec"] else "无此项"
        status, note = verdict(pair)
        if status == "fail":
            all_ok = False
        print(f"{pair['id']:<16}{off_cell:<11}{on_cell:<11}{status.upper()} {note}")
    print("-" * 72)
    for runner in off_runners + on_runners:
        if runner is not None and any(r["failed"] != 0 for r in runner.test_summary):
            runner.print_error_details()
    return all_ok


def expand_want(want):
    """--only 指定一侧 id 时, 自动纳入配对的另一侧 (ON <-> ON_OFF)."""
    out = set(want)
    for w in want:
        out.add(w + "_OFF" if not w.endswith("_OFF") else w[:-4])
    return out


class Tee:
    """同时写入多个文本流 (终端 + 结果文件), 带锁以支持多线程输出。"""

    def __init__(self, *streams):
        self.streams = streams
        self.lock = threading.Lock()

    def write(self, data):
        with self.lock:
            for s in self.streams:
                try:
                    s.write(data)
                except Exception:
                    pass

    def flush(self):
        with self.lock:
            for s in self.streams:
                try:
                    s.flush()
                except Exception:
                    pass

    def close(self):
        for s in self.streams[1:]:
            try:
                s.close()
            except Exception:
                pass


class Group:
    """一个配置组: 一份配置 + 一组共享该配置的 ON 测试.

    off 组使用全关配置, 所有 OFF 测试合并到一组一次性跑完.
    """

    _seq = itertools.count(1)

    def __init__(self, cfg, specs, label, off=False):
        self.cfg = cfg
        self.specs = specs
        self.label = label
        self.off = off
        self.no = next(self._seq)


def build_groups(on_specs, off_specs):
    """按 FEATURE_OVERRIDES 把 ON 测试按配置分组; OFF 测试合并为一组."""
    groups = []
    by_key = {}
    missing = []
    for s in on_specs:
        f = s.get("_file", "")
        override = FEATURE_OVERRIDES.get(f)
        if override is None:
            missing.append(f)
            override = {}
        # 用覆盖内容作为分组 key: 相同配置的功能合并到同一次启动
        key = tuple(sorted((cat, tuple(sorted(kv.items())))
                           for cat, kv in override.items()))
        if key not in by_key:
            cfg = apply_override(override)
            names = ", ".join(f"{c}.{k}" for c, kv in override.items() for k in kv)
            label = names if names else "全默认"
            by_key[key] = Group(cfg, [], label)
            groups.append(by_key[key])
        by_key[key].specs.append(s)
    if missing:
        print(f"[warn] 以下测试未声明 FEATURE_OVERRIDES, 将在全默认配置下运行: {missing}")
    if off_specs:
        groups.insert(0, Group(apply_override(None), list(off_specs), "原版基线(全关)", off=True))
    return groups


def _run_group_on_loader(group, loader, quiet, platform_parallel):
    """在一个配置组、一个平台上运行. 返回 (loader, runner)."""
    if group.off:
        tag = f"off_{loader}"
        world = f"EasyTweak OFF {loader}"
    else:
        safe = "".join(c if c.isalnum() else "_" for c in group.label)[:60]
        tag = f"g{group.no}_{loader}_{safe}"
        world = f"EasyTweak ON g{group.no} {loader}"
    runner = run_instance(loader, group.cfg, group.specs, world, quiet, tag)
    return loader, runner


def _main(args):
    import specs

    loaders = ["fabric", "neoforge"] if args.loader == "all" else [args.loader]
    if not args.platform_parallel and len(loaders) > 1:
        # 平台并发关闭时, 各平台顺序执行 (每个配置组仍占一个配置并发槽位)
        pass
    want = expand_want({s.strip().upper() for s in args.only.split(",") if s.strip()})
    cats = {s.strip() for s in args.cat.split(",") if s.strip()}
    files = set()
    for t in args.file.replace("\\", "/").split(","):
        t = t.strip()
        if not t:
            continue
        if t.startswith("./"):
            t = t[2:]
        files.add(t[:-3] if t.endswith(".py") else t)

    def select(full_list):
        out = []
        for s in full_list:
            if want and s["id"].upper() not in want:
                continue
            if cats and not any(s.get("_file", "").startswith(c + "/") for c in cats):
                continue
            if files:
                f = s.get("_file", "")
                f = f[:-3] if f.endswith(".py") else f
                if not any(t == f or f.endswith("/" + t) for t in files):
                    continue
            out.append(s)
        return out

    on_specs = select(specs.SPECS_ON)
    off_specs = select(specs.SPECS_OFF)
    total = len(on_specs) + len(off_specs)
    if total == 0:
        print("[select] 没有匹配的测试项")
        return 1
    groups = build_groups(on_specs, off_specs)
    print(f"[select] 修复相位 {len(on_specs)} 项 / 基线相位 {len(off_specs)} 项 "
          f"× {len(loaders)} 个加载器, 分为 {len(groups)} 个配置组")
    print(f"[concurrency] 配置并发={args.concurrency}, 平台并发={'开' if args.platform_parallel else '关'}")

    # 结果按平台归集: 每个平台可能有多个 Runner (每个配置组一个)
    on_runners = {loader: [] for loader in loaders}
    off_runners = {loader: [] for loader in loaders}
    counter = threading.Lock()

    def collect(loader, runner, is_off):
        with counter:
            (off_runners[loader] if is_off else on_runners[loader]).append(runner)

    # 配置级并发: 每个配置组占一个任务. 组内能同时跑的平台数由 platform_parallel 决定.
    def run_group(group):
        if args.platform_parallel:
            # 同组两平台并发; 各自的启动仍由 launch_lock 串行化
            with ThreadPoolExecutor(max_workers=len(loaders)) as pool:
                futs = [pool.submit(_run_group_on_loader, group, loader, True, True)
                        for loader in loaders]
                for fut in as_completed(futs):
                    loader, runner = fut.result()
                    collect(loader, runner, group.off)
        else:
            for loader in loaders:
                l, runner = _run_group_on_loader(group, loader, True, False)
                collect(l, runner, group.off)

    with ThreadPoolExecutor(max_workers=args.concurrency) as pool:
        futures = [pool.submit(run_group, g) for g in groups]
        for fut in as_completed(futures):
            try:
                fut.result()
            except Exception as e:  # noqa
                print(f"[group] 配置组异常: {e}")

    all_ok = True
    for loader in loaders:
        pairs = build_pairs(on_specs, off_specs, on_runners[loader], off_runners[loader])
        if not print_paired(loader, pairs, on_runners[loader], off_runners[loader]):
            all_ok = False

    for loader in loaders:
        write_config(loader, DEFAULT_CFG)
    print("[config] 已恢复默认配置文件 (全部关闭, 下次启动生效)")

    print("\n" + "=" * 72)
    print("全部配对判定通过。" if all_ok else "存在失败项, 详见上方判定表。")
    return 0 if all_ok else 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--loader", default="all", choices=["fabric", "neoforge", "all"])
    ap.add_argument("--concurrency", "-j", type=int, default=4,
                    help="配置并发数 (同时运行的配置组数, 默认 4)")
    ap.add_argument("--no-platform-parallel", action="store_true",
                    help="关闭平台并发: fabric/neoforge 改为顺序运行 (默认开启)")
    ap.add_argument("--only", default="", help="逗号分隔的测试 id, 只跑指定项目 (自动含基线侧)")
    ap.add_argument("--cat", default="", help="逗号分隔的类别文件夹名, 只跑指定类别")
    ap.add_argument("--file", default="",
                    help="逗号分隔的测试文件, 只跑指定项目 (可省略路径与 .py 后缀)")
    ap.add_argument("--result", default="",
                    help="结果文件路径 (默认 auto_test/test_result_<时间戳>.md)")
    args = ap.parse_args()
    args.platform_parallel = not args.no_platform_parallel
    if args.concurrency < 1:
        print("[warn] --concurrency 至少为 1, 已按 1 处理")
        args.concurrency = 1

    result_path = args.result or os.path.join(
        fw.HERE, "test_result_" + datetime.datetime.now().strftime("%Y-%m-%d_%H%M%S") + ".md")
    os.makedirs(os.path.dirname(os.path.abspath(result_path)), exist_ok=True)
    result_file = open(result_path, "w", encoding="utf-8")
    original_stdout = sys.stdout
    sys.stdout = Tee(original_stdout, result_file)
    try:
        print(f"# EasyTweak 自动测试结果（{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}）\n")
        print(f"- 范围参数: loader={args.loader} only={args.only!r} cat={args.cat!r} file={args.file!r}")
        print(f"- 并发: 配置并发={args.concurrency}, 平台并发={args.platform_parallel}")
        print(f"- 端口分配: fabric 从 {BASE_PORTS['fabric']} 起, neoforge 从 {BASE_PORTS['neoforge']} 起 "
              f"(步长 {PORT_STEP}, 每实例唯一)")
        print(f"- 游戏参数: 主音量 0 / maxFps 10 / renderDistance 4 / Vulkan\n")
        print("```text")
        start = time.time()
        rc = _main(args)
        print("```")
        print(f"\n- 耗时: {(time.time() - start) / 60:.1f} 分钟")
        print(f"- 退出码: {rc}")
        return rc
    finally:
        sys.stdout = original_stdout
        result_file.close()
        print(f"[result] 测试结果已写入 {result_path}")


if __name__ == "__main__":
    sys.exit(main())
