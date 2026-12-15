"""EasyTweak 自动化测试主脚本 (参考 EasyHopper auto_test, 相位式配置).

EasyTweak 没有运行时配置命令, 配置在启动时从 config/easytweak.yaml 读取一次,
因此按「相位」组织: 每个相位先把对应配置写入 <loader>/runs/client/config/easytweak.yaml,
再启动 (或复用) 对应加载器的客户端, 跑完该相位全部测试后退出游戏.

用法:
    python run_all.py                  # 全部相位: fabric-on, fabric-off, neoforge-on
    python run_all.py --phase on      # 只跑 fabric ON 相位
    python run_all.py --loader fabric --phase both   # fabric 两个相位
    python run_all.py --only CREEPER,PORTAL           # 只跑指定测试项 (按 id 过滤)
    python run_all.py --cat mob_griefing,enchantment   # 只跑指定类别文件夹
    python run_all.py --force                         # 忽略通过记录, 强制重跑
    python run_all.py --reset                         # 清空通过记录后退出

通过记录 (auto_test/passed.json): 实际执行且全部检查点通过的项目会被记录,
下次运行自动跳过 (不启动游戏); 失败/出错/被跳过的项目不会记录, 下次仍会执行.
跳过时按 loader+phase+id 维度匹配, 换加载器或相位不影响各自记录.

游戏通过项目 gradlew.bat 启动 (系统 gradle 亦可), MCTest 控制端口 25599.
启动前强制 options.txt 使用 vulkan 图形后端 (本机 OpenGL 会原生崩溃).
全部相位结束后恢复默认配置文件.
"""
import argparse
import glob
import json
import os
import shutil
import socket
import subprocess
import sys
import time

import framework as fw

if os.name == "nt":
    try:
        sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)
        sys.stderr.reconfigure(encoding="utf-8", line_buffering=True)
    except Exception:
        pass

ROOT = os.path.dirname(fw.HERE)
PORT = 25599
STARTUP_TIMEOUT = 300
SPECS_PATH = os.path.join(fw.HERE, "specs.py")
PASSED_FILE = os.path.join(fw.HERE, "passed.json")


def load_passed():
    """读取通过记录: {"<loader>:<phase>:<id>": {"file": ..., "time": ...}}"""
    try:
        with open(PASSED_FILE, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def save_passed(record):
    try:
        with open(PASSED_FILE, "w", encoding="utf-8") as f:
            json.dump(record, f, ensure_ascii=False, indent=1, sort_keys=True)
    except OSError as e:
        print(f"[record] 写入通过记录失败: {e}")


def mark_passed(loader, phase, ids, file_map):
    record = load_passed()
    stamp = time.strftime("%Y-%m-%d %H:%M:%S")
    for tid in ids:
        record[f"{loader}:{phase}:{tid}"] = {"file": file_map.get(tid, ""), "time": stamp}
    save_passed(record)

# 各配置项的默认值 (ModConfig.java), 测试结束后恢复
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

# ON 相位: 全部功能开启, 刷怪笼参数与堆叠数改为测试值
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
    path = os.path.join(ROOT, loader, "runs", "client", "options.txt")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    lines = []
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            lines = f.read().splitlines()
    keys = {"preferredGraphicsBackend": '"vulkan"', "startedCleanly": "true"}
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


def shutdown_game(mc, proc, logf, loader):
    port = PORT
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


def run_phase(loader, phase, specs):
    print(f"\n================ {loader.upper()} 相位 {phase.upper()} "
          f"({len(specs)} 项) ================")
    cfg = ON_CFG if phase == "on" else DEFAULT_CFG
    path = write_config(loader, cfg)
    print(f"[config] 已写入 {path}")
    mc = None
    proc = None
    logf = None
    runner = None
    if port_open():
        # 配置随启动读取, 已运行的客户端必须退出后重启
        try:
            old = fw.MC(timeout=8)
            old.quit()
            old.close()
        except Exception:
            pass
        wait_ports_closed([PORT], 120)
        print("[game] 已退出旧客户端 (配置需随启动加载)")
    mc, proc, logf = launch_game(loader, PORT)
    try:
        base_y, grass_y = fw.setup_world(mc, f"EasyTweak Test {phase} {loader}")
        print(f"[world] grass_y={grass_y} base_y={base_y}")
        mc.unfreeze()
        runner = fw.Runner(mc, base_y)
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
    finally:
        shutdown_game(mc, proc, logf, loader)
    return runner


def print_merged(results, skipped=None):
    print("\n================ 合并结果 ================")
    all_ok = True
    for (label, runner) in results:
        print(f"--- {label} ---")
        if runner is None:
            print("  启动失败 / 未执行")
            all_ok = False
            continue
        for r in runner.test_summary:
            if r["failed"] == -1:
                cell = "ERR"
                all_ok = False
            elif r["failed"] > 0:
                cell = f"✘ {r['passed']}/{r['checks']}"
                all_ok = False
            else:
                cell = f"✔ {r['passed']}/{r['checks']}"
            print(f"  {r['id']:<14} {cell}")
        if any(x["failed"] != 0 for x in runner.test_summary):
            runner.print_error_details()
    print("-" * 40)
    if skipped:
        print(f"已跳过 {len(skipped)} 个历史通过项 (不重跑): "
              + ", ".join(f"{label}:{tid}" for label, tid in skipped))
    if all_ok:
        print("全部执行项通过。")
    return 0 if all_ok else 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--loader", default="all", choices=["fabric", "neoforge", "all"])
    ap.add_argument("--phase", default="all", choices=["on", "off", "all"])
    ap.add_argument("--only", default="", help="逗号分隔的测试 id, 只跑指定项目")
    ap.add_argument("--cat", default="", help="逗号分隔的类别文件夹名, 只跑指定类别 (如 mob_griefing,enchantment)")
    ap.add_argument("--force", action="store_true", help="忽略通过记录, 强制重跑所有选中项")
    ap.add_argument("--reset", action="store_true", help="清空通过记录后退出")
    args = ap.parse_args()

    import specs

    if args.reset:
        save_passed({})
        print("[record] 已清空通过记录")
        return 0

    loaders = ["fabric", "neoforge"] if args.loader == "all" else [args.loader]
    phases = ["on", "off"] if args.phase == "all" else [args.phase]
    want = {s.strip().upper() for s in args.only.split(",") if s.strip()}
    cats = {s.strip() for s in args.cat.split(",") if s.strip()}
    passed = {} if args.force else load_passed()

    plan = []
    for loader in loaders:
        for phase in phases:
            # OFF 负控相位只对 fabric 跑一遍即可 (common 逻辑一致)
            if phase == "off" and loader != "fabric":
                continue
            plan.append((loader, phase))

    results = []
    skipped_all = []
    for loader, phase in plan:
        full_list = specs.SPECS_ON if phase == "on" else specs.SPECS_OFF
        spec_list = []
        skipped = []
        for s in full_list:
            key = f"{loader}:{phase}:{s['id']}"
            if not args.force and key in passed:
                skipped.append(s["id"])
                continue
            if want and s["id"].upper() not in want:
                continue
            if cats and not any(s.get("_file", "").startswith(c + "/") for c in cats):
                continue
            spec_list.append(s)
        if skipped:
            skipped_all += [(f"{loader}-{phase}", tid) for tid in skipped]
            print(f"[skip] {loader}-{phase}: 已通过 {len(skipped)} 项, 跳过: {', '.join(skipped)}")
        if not spec_list:
            continue  # 全部已通过/无匹配: 不启动游戏
        runner = run_phase(loader, phase, spec_list)
        results.append((f"{loader}-{phase}", runner))
        # 记录本轮实际执行且全部检查通过的项
        if runner is not None:
            ok_ids = [r["id"] for r in runner.test_summary
                      if r["checks"] > 0 and r["failed"] == 0]
            if ok_ids:
                mark_passed(loader, phase, ok_ids,
                            {s["id"]: s.get("_file", "") for s in spec_list})
                print(f"[record] {loader}-{phase}: 已记录通过 {len(ok_ids)} 项")

    if skipped_all:
        print(f"\n[skip] 累计跳过已通过项 {len(skipped_all)} 个 (用 --force 强制重跑, --reset 清空记录)")

    write_default = True
    for loader in loaders:
        write_config(loader, DEFAULT_CFG)
    if write_default:
        print("[config] 已恢复默认配置文件 (全部关闭, 下次启动生效)")

    return print_merged(results, skipped_all)


if __name__ == "__main__":
    sys.exit(main())
