"""EasyTweak 自动化测试主脚本 (原版基线 + 修复 配对判定).

EasyTweak 没有运行时配置命令, 配置在启动时从 config/easytweak.yaml 读取一次.
每个测试按两个相位运行, 两个加载器均完整运行:
  - OFF 基线相位: 原版配置 (全部关闭), 验证原版行为确实存在 (证明测试方法有效).
  - ON  修复相位: 修改配置 (全部开启), 验证 mod 修改生效.

只有"原版基线有效"且"修改后生效"同时成立, 该测试才判定成功. 基线结果先暂存,
不在当相位单独宣布成功; 全部相位跑完后按测试项统一配对输出最终结论.

每次运行都执行完整的选中测试集, 不使用通过记录. 开发时可用 --only / --cat /
--file 缩小范围 (会自动同时选中对应的基线/修复两侧).

用法:
    python run_all.py                          # fabric/neoforge × 基线/修复 全部测试
    python run_all.py --only MOB_CREEPER       # 只跑指定测试 (自动含基线侧)
    python run_all.py --cat mob_griefing       # 只跑指定类别
    python run_all.py --file mob_griefing/test_creeper.py
    python run_all.py --loader neoforge        # 只跑指定加载器

游戏通过项目 gradlew.bat 启动, MCTest 控制端口 25599.
启动前强制 options.txt 使用 vulkan 图形后端 (本机 OpenGL 会原生崩溃).
全部相位结束后恢复默认配置文件.
"""
import argparse
import datetime
import glob
import os
import socket
import subprocess
import sys
import threading
import time

import framework as fw

if os.name == "nt":
    try:
        sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)
        sys.stderr.reconfigure(encoding="utf-8", line_buffering=True)
    except Exception:
        pass

ROOT = os.path.dirname(fw.HERE)
# 双端并行: 每个加载器使用独立控制端口, 避免 WebSocket 冲突 (MCTest 通过 MCTEST_PORT 环境变量读取)
PORTS = {"fabric": 25599, "neoforge": 25600}
PORT = PORTS["fabric"]  # 兼容旧引用
STARTUP_TIMEOUT = 300

# 各配置项默认值 (ModConfig.java), 基线相位与测试结束后恢复
DEFAULT_CFG = {
    "MobGriefing": {"Disable_Enderman_Pick_Up": False, "Disable_Creeper_Griefing": False,
                    "Disable_Ghast_Griefing": False, "Disable_Zombie_Break_Door": False},
    "GameRule": {"Disable_Nether_Portal_Spawning_Zombified_Piglin": False,
                 "Disable_Bat_Spawning": False, "Disable_Ghast_Spawning_Above_Bedrock": False,
                 "Disable_Trample": False, "Drop_Player_Head": False,
                 "Fast_Budding_Amethyst": False, "Superb_Medical_Skill": False},
    "BetterSpawner": {"Enable": False, "Player_Range": 16, "Max_Nearby": 6,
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

# 修复相位: 全部功能开启, 刷怪笼参数与堆叠数改为测试值
ON_CFG = {
    "MobGriefing": {"Disable_Enderman_Pick_Up": True, "Disable_Creeper_Griefing": True,
                    "Disable_Ghast_Griefing": True, "Disable_Zombie_Break_Door": True},
    "GameRule": {"Disable_Nether_Portal_Spawning_Zombified_Piglin": True,
                 "Disable_Bat_Spawning": True, "Disable_Ghast_Spawning_Above_Bedrock": True,
                 "Disable_Trample": True, "Drop_Player_Head": True,
                 "Fast_Budding_Amethyst": True, "Superb_Medical_Skill": True},
    "BetterSpawner": {"Enable": True, "Player_Range": 4, "Max_Nearby": 3,
                      "Min_Delay": 2, "Max_Delay": 3, "Spawner_Range": 2,
                      "Spawner_Height": 3, "Spawner_Count": 2,
                      "Disable_Light_Restriction": True, "Disable_Fluid_Restriction": True},
    "Enchantment": {"Disable_Enchantments_Conflict": True, "Real_Infinity": True,
                    "Better_Crossbow": True, "Never_Expensive": True, "Better_Mending": True},
    "StackableItem": {"Potions": 16, "Snowball": 64, "Bed": 8},
    "LootTable": {"Always_Drop_Blaze_Rod": True, "Wither_Skeleton_Drop_Skull": True,
                  "Mineable_Budding_Amethyst": True},
    "MobActivity": {"Disable_Piglin_Zombify": True, "Creeper_Attack_Snow_Golem": True},
    "Recipes": {"Enchanted_Golden_Apple": True, "Budding_Amethyst": True},
}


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
    """启动前写入 options.txt: Vulkan 后端 + 静音/低帧率/短视距, 降低双端并行时的资源占用.

    经 MCTest 用冻结时间步进而非真实等待推进游戏, 低 FPS 不影响测试判定;
    视距 4 区块足够覆盖所有本地测试区 (测试原点间距仅 10 格)。
    """
    path = os.path.join(ROOT, loader, "runs", "client", "options.txt")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    lines = []
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            lines = f.read().splitlines()
    keys = {
        "preferredGraphicsBackend": '"vulkan"',
        "startedCleanly": "true",
        # 性能/静音设置: 主音量 0 (静音), 关闭垂直同步并把帧率上限设为 10, 视距 4 区块
        "soundCategory_master": "0.0",
        "enableVsync": "false",
        "maxFps": "10",
        # graphicsPreset 必须为 custom, 否则 fancy 预设会在启动时把 renderDistance 覆盖回 16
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


def port_open(port=PORT, timeout=1.0):
    try:
        with socket.create_connection(("127.0.0.1", port), timeout=timeout):
            return True
    except OSError:
        return False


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


def print_crash_logs(loader):
    print(f"\n########## {loader} 崩溃/退出日志 ##########")
    glog = os.path.join(ROOT, "build", "mctest-logs", f"auto_test_{loader}.log")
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


def wait_launch(loader, proc, port, timeout_s=STARTUP_TIMEOUT):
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


def launch_game(loader, port):
    ensure_vulkan(loader)
    logdir = os.path.join(ROOT, "build", "mctest-logs")
    os.makedirs(logdir, exist_ok=True)
    gradlew = os.path.join(ROOT, "gradlew.bat")
    if not os.path.exists(gradlew):
        raise RuntimeError(f"未找到 gradlew: {gradlew}")
    env = os.environ.copy()
    env["MCTEST_PORT"] = str(port)
    logf = open(os.path.join(logdir, f"auto_test_{loader}.log"), "w", encoding="utf-8")
    print(f"[game] 启动 gradlew :{loader}:runClient (控制端口 {port}) ...")
    proc = subprocess.Popen(
        ["cmd", "/c", gradlew, f":{loader}:runClient", "--console=plain"],
        cwd=ROOT, env=env, stdout=logf, stderr=logf)
    try:
        mc = wait_launch(loader, proc, port)
    except Exception:
        logf.close()
        kill_tree(proc)
        print_crash_logs(loader)
        raise
    return mc, proc, logf


def shutdown_game(mc, proc, logf, loader, port=PORT):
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
    print(f"[game] {loader} 客户端已关闭")


def run_phase(loader, phase, specs, quiet=False):
    port = PORTS[loader]
    cfg = DEFAULT_CFG if phase == "off" else ON_CFG
    print(f"\n================ {loader.upper()} {phase.upper()} 相位 ({len(specs)} 项, 端口 {port}) ================")
    path = write_config(loader, cfg)
    print(f"[config] 已写入 {path}")
    mc = None
    proc = None
    logf = None
    runner = None
    if port_open(port):
        # 配置随启动读取, 已运行的客户端必须退出后重启
        try:
            old = fw.MC(url=f"ws://127.0.0.1:{port}/", timeout=8)
            old.quit()
            old.close()
        except Exception:
            pass
        wait_ports_closed([port], 120)
        print(f"[{loader}] 已退出旧客户端 (配置需随启动加载)")
    mc, proc, logf = launch_game(loader, port)
    try:
        base_y, grass_y = fw.setup_world(mc, f"EasyTweak Test {phase} {loader}")
        print(f"[{loader}] grass_y={grass_y} base_y={base_y}")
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
            print(f"[{loader}] 游戏中途退出: {runner.game_lost}")
            print_crash_logs(loader)
    except fw.GameLostError as e:
        print(f"[{loader}] 客户端连接中断: {e}")
        print_crash_logs(loader)
    except Exception as e:  # noqa
        print(f"[{loader}] 相位异常: {e}")
        print_crash_logs(loader)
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


def build_pairs(on_list, off_list, on_runner, off_runner):
    """按测试文件配对 ON/OFF 结果, 保持 ON 列表顺序."""
    off_file = {s["id"]: s.get("_file", s["id"]) for s in off_list}
    on_file = {s["id"]: s.get("_file", s["id"]) for s in on_list}
    off_res = {}
    if off_runner:
        for r in off_runner.test_summary:
            off_res[off_file.get(r["id"], r["id"])] = r
    on_res = {}
    if on_runner:
        for r in on_runner.test_summary:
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


def print_paired(label, pairs, on_runner, off_runner):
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
    for runner in (off_runner, on_runner):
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
    """同时写入多个文本流 (终端 + 结果文件), 带锁以支持双端并行线程输出。"""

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


def _parallel_phase(loaders, phase, specs):
    """同一相位内并行启动所有加载器, 各自一次跑完该相位全部测试。"""
    out = {}
    threads = []

    def worker(loader):
        out[loader] = run_phase(loader, phase, specs, quiet=True)

    for loader in loaders:
        t = threading.Thread(target=worker, args=(loader,), daemon=True)
        threads.append(t)
        t.start()
    for t in threads:
        t.join()
    return out


def _main(args):
    import specs

    loaders = ["fabric", "neoforge"] if args.loader == "all" else [args.loader]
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
    print(f"[select] 修复相位 {len(on_specs)} 项 / 基线相位 {len(off_specs)} 项 "
          f"× {len(loaders)} 个加载器")

    # 双端并行: 基线相位同时启动 fabric/neoforge 各一次, 修复相位同理。
    # 每个客户端启动后一次性跑完该相位全部测试, 从原来的 4 轮启动压缩为 2 轮。
    if off_specs:
        off_map = _parallel_phase(loaders, "off", off_specs)
    else:
        off_map = {}
    if on_specs:
        on_map = _parallel_phase(loaders, "on", on_specs)
    else:
        on_map = {}
    results = {loader: (on_map.get(loader), off_map.get(loader)) for loader in loaders}

    all_ok = True
    for loader in loaders:
        on_runner, off_runner = results[loader]
        pairs = build_pairs(on_specs, off_specs, on_runner, off_runner)
        if not print_paired(loader, pairs, on_runner, off_runner):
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
    ap.add_argument("--only", default="", help="逗号分隔的测试 id, 只跑指定项目 (自动含基线侧)")
    ap.add_argument("--cat", default="", help="逗号分隔的类别文件夹名, 只跑指定类别")
    ap.add_argument("--file", default="",
                    help="逗号分隔的测试文件, 只跑指定项目 (可省略路径与 .py 后缀)")
    ap.add_argument("--result", default="",
                    help="结果文件路径 (默认 auto_test/test_result_<时间戳>.md)")
    args = ap.parse_args()

    result_path = args.result or os.path.join(
        fw.HERE, "test_result_" + datetime.datetime.now().strftime("%Y-%m-%d_%H%M%S") + ".md")
    os.makedirs(os.path.dirname(os.path.abspath(result_path)), exist_ok=True)
    result_file = open(result_path, "w", encoding="utf-8")
    original_stdout = sys.stdout
    sys.stdout = Tee(original_stdout, result_file)
    try:
        print(f"# EasyTweak 自动测试结果（{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}）\n")
        print(f"- 范围参数: loader={args.loader} only={args.only!r} cat={args.cat!r} file={args.file!r}")
        print(f"- 端口映射: fabric={PORTS['fabric']}, neoforge={PORTS['neoforge']} (双端并行)")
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
