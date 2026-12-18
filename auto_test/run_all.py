"""EasyTweak 自动化测试：动态 Mixin 注入审计（仅开发态）。

原理：MixinConfigPlugin 在 shouldApplyMixin() 中对每个声明的 mixin 做一次决策。
仅当 JVM 带 -Deasytweak.audit=true 时（由两个 loader 的 Gradle dev-run 注入），插件把每次
决策以 "APPLY/SKIP <完整类名>" 追加到 config/easytweak.mixin-audit-<MCTEST_PORT>.log。
发布 jar 的启动环境无此属性，故 release 状态完全不受影响。

测试不再验证游戏内行为，而是验证「实际注入的 mixin 集合 == 开启功能对应的集合」：
  - 完整性：三个 mixins.json 里声明的每个 mixin 都必须有一条决策记录；
  - 严格匹配：APPLY 集合必须与案例期望完全相等（既不遗漏，也不多注入）。

典型案例见 CASES。每个案例 × 每个加载器启动一次客户端，就绪后读取审计日志判定。
不再有原版基线（OFF）相位——未开启的功能本就不会注入 mixin，无需验证其游戏行为。

并发模型（两级，相互独立）：
  - 配置并发 (--concurrency, 默认 4)：同时最多 N 个案例在跑。
  - 平台并发 (默认开启, --no-platform-parallel 关闭)：每个案例同时启动 fabric + neoforge。
  启动由 launch_lock 串行（共享配置文件与审计标记目录），就绪后并发读取各自端口的日志。

用法：
    python run_all.py                              # 全部案例 × 双平台
    python run_all.py --concurrency 2              # 配置并发 2
    python run_all.py --no-platform-parallel       # 双平台顺序执行
    python run_all.py --loader neoforge            # 只跑 neoforge
    python run_all.py --only MX_OFF,MX_REAL_INFINITY  # 只跑指定案例
    python run_all.py --result out.md              # 指定结果文件
"""
import argparse
import datetime
import glob
import itertools
import json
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
MIXIN_ROOT = "com.dearxuan.easytweak.mixin."
BASE_PORTS = {"fabric": 25700, "neoforge": 25800}
PORT_STEP = 2
PORT_RANGE = 200
STARTUP_TIMEOUT = 300

launch_lock = threading.Lock()
_port_lock = threading.Lock()
_used_ports = set()

# 各配置项默认值 (ModConfig.java)，测试结束后恢复用
DEFAULT_CFG = {
    "MobGriefing": {"Disable_Enderman_Pick_Up": False, "Disable_Creeper_Griefing": False,
                    "Disable_Ghast_Griefing": False, "Disable_Zombie_Break_Door": False},
    "GameRule": {"Disable_Nether_Portal_Spawning_Zombified_Piglin": False,
                 "Disable_Bat_Spawning": False, "Disable_Ghast_Spawning_Above_Bedrock": False,
                 "Disable_Trample": False, "Drop_Player_Head": False,
                 "Fast_Budding_Amethyst": False, "Fast_Zombie_Villager_Cure": False},
    "BetterSpawner": {"Drop_Spawner_Itself": False, "No_Experience": False,
                      "Mob_Drop_Spawn_Egg": False, "Egg_Swap_Drop_Original": False,
                      "Player_Range": 16, "Max_Nearby_Mobs": 6,
                      "Min_Delay": 200, "Max_Delay": 800, "Spawner_Range": 8,
                      "Spawner_Height": 3, "Spawner_Count": 4,
                      "Disable_Light_Restriction": False, "Disable_Fluid_Restriction": False},
    "Enchantment": {"Disable_Enchantments_Conflict": False, "Real_Infinity": False,
                    "Better_Crossbow": False, "Never_Expensive": False, "Better_Mending": False},
    "StackableItem": {"Potions": 1, "Snowball": 16, "Bed": 1},
    "LootTable": {"Blaze_Drop_Rod": False, "Wither_Skeleton_Drops": False,
                  "Drop_Budding_Amethyst_Itself": False},
    "MobActivity": {"Disable_Piglin_Zombify": False, "Creeper_Attack_Snow_Golem": False},
    "Recipes": {"Enchanted_Golden_Apple": False, "Budding_Amethyst": False},
}

# 典型案例：每项指定配置覆盖与期望注入的 mixin（相对 MIXIN_ROOT，去掉根前缀）。
# expect 可以是两个加载器通用的列表，或按加载器分别给出（loader 专属 mixin 时用）。
CASES = [
    {
        "id": "MX_OFF",
        "title": "全部关闭 → 不注入任何 mixin",
        "override": {},
        "expect": [],
    },
    {
        "id": "MX_RULES",
        "title": "开启禁止蝙蝠+踩踏 → 仅注入对应两个 mixin",
        "override": {"GameRule": {"Disable_Bat_Spawning": True, "Disable_Trample": True}},
        "expect": ["gameRule.batSpawning.BatMixin", "gameRule.trample.FarmlandMixin"],
    },
    {
        "id": "MX_REAL_INFINITY",
        "title": "开启无限附魔(单配置多包) → 功能 mixin + 共用补丁均注入",
        "override": {"Enchantment": {"Real_Infinity": True}},
        "expect": ["enchantment.realInfinity.PlayerMixin", "registry.patches.FileToIdConverterMixin"],
    },
    {
        "id": "MX_STACKABLE",
        "title": "数值配置偏离默认 → 仅注入对应三项 mixin",
        "override": {"StackableItem": {"Potions": 16, "Snowball": 64, "Bed": 8}},
        "expect": ["stackableItem.potions.PotionItemMixin", "stackableItem.snowball.SnowballItemMixin",
                   "stackableItem.bed.BedItemMixin"],
    },
    {
        "id": "MX_LIGHT_RESTRICTION",
        "title": "开启取消光照限制 → 各加载器仅注入自己的那组 mixin",
        "override": {"BetterSpawner": {"Disable_Light_Restriction": True}},
        "expect": {
            "fabric": ["betterSpawner.lightRestriction.BaseSpawnerLightMixin",
                       "betterSpawner.lightRestriction.BaseSpawnerVanillaSpawnChecksMixin"],
            "neoforge": ["betterSpawner.lightRestriction.BaseSpawnerLightMixin",
                         "betterSpawner.spawnCheckNeoForge.BaseSpawnerNeoForgeMixin"],
        },
    },
]


def apply_override(override):
    cfg = {cat: dict(entries) for cat, entries in DEFAULT_CFG.items()}
    for cat, entries in (override or {}).items():
        cfg.setdefault(cat, {}).update(entries)
    return cfg


def yaml_text(cfg):
    lines = ["# EasyTweak Configuration File (auto_test mixin audit)", ""]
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


def audit_log_path(loader, port):
    return os.path.join(ROOT, loader, "runs", "client", "config", f"easytweak.mixin-audit-{port}.log")


def clean_audit_logs(loader, port=None):
    """删除审计日志。port=None 时清理该加载器全部审计日志。"""
    if port is None:
        targets = glob.glob(os.path.join(ROOT, loader, "runs", "client", "config",
                                         "easytweak.mixin-audit-*.log"))
    else:
        targets = [audit_log_path(loader, port)]
    for p in targets:
        try:
            os.remove(p)
        except OSError:
            pass


def declared_mixins(loader):
    """返回该加载器实际声明的 mixin 相对名集合（common + 加载器专属）。"""
    paths = [
        os.path.join(ROOT, "common", "src", "main", "resources", "easytweak.mixins.json"),
        os.path.join(ROOT, loader, "src", "main", "resources", f"easytweak.{loader}.mixins.json"),
    ]
    out = set()
    for path in paths:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        # runClient 只加载 mixins + client；server 数组在客户端运行不参与
        for key in ("mixins", "client"):
            out.update(data.get(key, []))
    return out


def parse_audit_log(path):
    applied, skipped = set(), set()
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            status, sep, name = line.partition(" ")
            if not sep:
                continue
            if status not in ("APPLY", "SKIP"):
                raise RuntimeError(f"审计日志出现未知状态: {line!r}")
            name = name.strip()
            if name.startswith(MIXIN_ROOT):
                name = name[len(MIXIN_ROOT):]
            (applied if status == "APPLY" else skipped).add(name)
    return applied, skipped


def expected_for(case, loader):
    exp = case["expect"]
    if isinstance(exp, dict):
        return set(exp[loader])
    return set(exp)


def audit_case(case, loader, log_path):
    """返回 (是否通过, 说明列表, 注入数量)。"""
    if not os.path.exists(log_path):
        return False, [f"审计日志缺失: {log_path}"], None
    applied, skipped = parse_audit_log(log_path)
    declared = declared_mixins(loader)
    expected = expected_for(case, loader)

    notes = []
    undecided = declared - applied - skipped
    if undecided:
        notes.append(f"无决策记录: {sorted(undecided)}")
    unexpected = (applied | skipped) - declared
    if unexpected:
        notes.append(f"非本加载器声明的 mixin: {sorted(unexpected)}")
    missing = expected - applied
    if missing:
        notes.append(f"应注入但未注入: {sorted(missing)}")
    extra = applied - expected
    if extra:
        notes.append(f"不应注入却注入: {sorted(extra)}")
    detail = f"注入 {len(applied)} 个 / 声明 {len(declared)} 个"
    return (not notes), notes, detail


def ensure_vulkan(loader):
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


def run_case(case, loader):
    """启动单个客户端，读取其审计日志判定。返回按案例 id 索引的结果 dict。"""
    port = allocate_port(loader)
    log_name = f"audit_{case['id']}_{loader}.log"
    log_path = audit_log_path(loader, port)
    result = {"case": case["id"], "title": case["title"], "loader": loader,
              "ok": False, "notes": [], "detail": "", "error": None}
    with launch_lock:
        path = write_config(loader, apply_override(case["override"]))
        clean_audit_logs(loader, port)  # 仅删本端口日志，避免并发误删其他实例
        print(f"[config] 已写入 {path}  ({case['id']}/{loader})")
        mc, proc, logf = launch_game(loader, port, log_name)
    try:
        ok, notes, detail = audit_case(case, loader, log_path)
        result.update(ok=ok, notes=notes, detail=detail or "")
    except Exception as e:  # noqa
        result["error"] = str(e)
        print_crash_logs(loader, log_name)
    finally:
        try:
            shutdown_game(mc, proc, logf, loader, port)
        except Exception as e:  # noqa
            result["error"] = (result["error"] or "") + f" 关闭客户端异常: {e}"
    return result


def _sum_state(r):
    if r is None:
        return "missing"
    if r.get("error"):
        return "error"
    return "pass" if r["ok"] else "fail"


class Tee:
    """同时写入多个文本流 (终端 + 结果文件)，带锁以支持多线程输出。"""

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


def _main(args):
    loaders = ["fabric", "neoforge"] if args.loader == "all" else [args.loader]
    want = {s.strip().upper() for s in args.only.split(",") if s.strip()}
    cases = [c for c in CASES if not want or c["id"].upper() in want]
    total = len(cases) * len(loaders)
    if total == 0:
        print("[select] 没有匹配的案例")
        return 1
    print(f"[select] {len(cases)} 个案例 × {len(loaders)} 个加载器 = {total} 次启动")
    print(f"[concurrency] 配置并发={args.concurrency}, 平台并发={'开' if args.platform_parallel else '关'}")
    print("[audit] 依赖 dev-run 的 -Deasytweak.audit=true，release 构建无此属性")

    results = {}
    counter = threading.Lock()

    def collect(case, loader, r):
        with counter:
            results[(case["id"], loader)] = r

    def run_case_on_loader(case, loader):
        collect(case, loader, run_case(case, loader))

    def run_group(case):
        if args.platform_parallel:
            with ThreadPoolExecutor(max_workers=len(loaders)) as pool:
                futs = [pool.submit(run_case_on_loader, case, loader) for loader in loaders]
                for fut in as_completed(futs):
                    try:
                        fut.result()
                    except Exception as e:  # noqa
                        print(f"[case] 案例 {case['id']} 异常: {e}")
        else:
            for loader in loaders:
                try:
                    run_case_on_loader(case, loader)
                except Exception as e:  # noqa
                    print(f"[case] 案例 {case['id']}/{loader} 异常: {e}")

    try:
        with ThreadPoolExecutor(max_workers=args.concurrency) as pool:
            futs = [pool.submit(run_group, c) for c in cases]
            for fut in as_completed(futs):
                try:
                    fut.result()
                except Exception as e:  # noqa
                    print(f"[group] 案例组异常: {e}")
    finally:
        for loader in loaders:
            clean_audit_logs(loader)
            write_config(loader, DEFAULT_CFG)
        print("[config] 已恢复默认配置并清理审计日志")

    marks = {"pass": "PASS 通过", "fail": "FAIL 失败", "error": "ERR 异常", "missing": "?? 未跑"}
    print("\n================ Mixin 注入审计判定 ================")
    header = f"{'案例ID':<22}{'说明':<44}" + "".join(f"{l:<12}" for l in loaders)
    print(header)
    print("-" * len(header))
    all_ok = True
    for case in cases:
        cells = []
        for loader in loaders:
            st = _sum_state(results.get((case["id"], loader)))
            cells.append(marks.get(st, st))
            if st != "pass":
                all_ok = False
        print(f"{case['id']:<22}{case['title']:<44}" + "".join(f"{c:<12}" for c in cells))
    print("-" * len(header))

    bad = [r for r in results.values() if not r["ok"] or r["error"]]
    if bad:
        print("\n---------- 失败详情 ----------")
        for r in bad:
            print(f"\n[{r['case']}/{r['loader']}] {r['detail'] or '无审计数据'}")
            if r["error"]:
                print(f"  异常: {r['error']}")
            for note in r["notes"]:
                print(f"  - {note}")

    print("\n" + "=" * 72)
    print("全部注入审计通过。" if all_ok else "存在失败项，详见上方判定表。")
    return 0 if all_ok else 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--loader", default="all", choices=["fabric", "neoforge", "all"])
    ap.add_argument("--concurrency", "-j", type=int, default=4,
                    help="配置并发数 (同时运行的案例数, 默认 4)")
    ap.add_argument("--no-platform-parallel", action="store_true",
                    help="关闭平台并发: fabric/neoforge 改为顺序运行 (默认开启)")
    ap.add_argument("--only", default="", help="逗号分隔的案例 id, 只跑指定案例")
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
        print(f"# EasyTweak Mixin 注入审计结果（{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}）\n")
        print(f"- 范围: loader={args.loader} only={args.only!r}")
        print(f"- 并发: 配置并发={args.concurrency}, 平台并发={args.platform_parallel}")
        print(f"- 判定: 每个声明的 mixin 必须有且仅有一条 APPLY/SKIP 决策，且 APPLY 集合与案例期望严格相等\n")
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
