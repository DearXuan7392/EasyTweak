"""EasyTweak auto-test framework engine.

Adapted from the EasyHopper auto_test framework. Key differences:
- Config is applied per phase by writing config/easytweak.yaml BEFORE the client
  launches (EasyTweak has no runtime config command), so run_all.py drives phases.
- Richer action/expect vocabulary for entity AI tests (summon / damage / mine /
  craft / shoot), see do_action() and check_expect().

Each test item is a SPEC dict (normally defined in specs.py):

    SPEC = {
      "id": "A1",
      "title": "...",
      "space": [dx, dy, dz],                # footprint needed (blocks)
      "blocks": [ {"pos":[rx,ry,rz], "id":"minecraft:stone"}, ... ],
                                            # relative to test origin; ry=0 is first air above ground
      "timeline": [
         {"tick": 0,
          "expect": [ ... ],                # checked AFTER stepping to this tick, BEFORE actions
          "actions": [ ... ]},              # executed while frozen at this tick
          ...
       ],
      "skip": "理由"                         # 可选: 无法稳定自动化时保留文件但跳过
    }

Relative block coords [rx,ry,rz] map to absolute (origin_x+rx, base_y+ry, origin_z+rz)
where base_y = grass_y + 1 (first air above the superflat surface).

Action kinds (a):
  cmd            cmd, ticks            -> raw server command (executed as the player);
                                           supports {oy<N>} = base_y + N coordinate placeholder
  gamerule       rule, value           -> /gamerule
  summon         type, at=[dx,dy,dz], nbt -> summon entity with optional SNBT
  give           item, count, comps    -> /give @s minecraft:item[components] count
  damage         tag, amount, dtype, by_player -> /damage @e[tag=..] amount dtype [by @s]
  tp_rel         d=[dx,dy,dz]          -> teleport player relative to origin
  look_at_rel    d=[dx,dy,dz]          -> turn player towards point
  select         item                  -> put item into main hand
  use            ticks                 -> hold right click (use/bow charge), release after ticks
  use_on_rel     d=[dx,dy,dz], face    -> right click a block face
  interact       type                  -> right click nearest entity of type
  break_rel      d=[dx,dy,dz], timeout -> mine a block (unfreezes the world during the dig)
  craft          item, times           -> craft through the recipe book at a crafting table
  realwait       seconds               -> real-time wait (world keeps running unfrozen)
  kill           type                  -> /kill @e[type=...]

Expect kinds (e):
  block          pos, id               -> block id equals
  blocks_in      positions, exclude/include, min, max, label -> count blocks matching
  nbt            pos, key, value       -> int in block entity SNBT equals
  nbt_contains   pos, text             -> block entity SNBT contains text
  entities       type, min, max, min_y -> entity count (client view, around player)
  item_entities  items=[(id,min)...], max_total -> per-item min counts among drops
  entity_data    selector, key, op, value -> /data get entity <sel> <key> compared numerically
  cmd            cmd, contains         -> command output contains text
  cmd_not        cmd, contains         -> command output must not contain text

Output: one live line per task; per-task logs kept in memory, printed for failures only.
"""
import importlib.util
import json
import os
import re
import sys
import threading
import time
import unicodedata

import websocket

URL = "ws://127.0.0.1:25599/"
HERE = os.path.dirname(os.path.abspath(__file__))

if os.name == "nt":
    os.system("")

GREEN = "\033[32m"
RED = "\033[31m"
DIM = "\033[2m"
RESET = "\033[0m"
SPINNER = "⠋⠙⠹⠸⠼⠴⠦⠧⠇⠏"


class GameLostError(RuntimeError):
    """与客户端的连接中断（进程退出/崩溃/卡死超时），区别于普通 RPC 错误。"""


# --------------------------------------------------------------------------- RPC
class MC:
    def __init__(self, url=URL, timeout=240):
        self.ws = websocket.create_connection(url, timeout=timeout)
        self._id = 0

    def call(self, method, **params):
        self._id += 1
        mid = self._id
        try:
            self.ws.send(json.dumps({"id": mid, "method": method, "params": params}))
            while True:
                raw = self.ws.recv()
                if not raw:
                    raise GameLostError("连接已关闭（游戏进程可能已退出）")
                msg = json.loads(raw)
                if msg.get("id") == mid:
                    if msg.get("error") is not None:
                        raise RuntimeError(f"{method} error: {msg['error']}")
                    return msg.get("result")
        except (websocket.WebSocketException, OSError) as e:
            raise GameLostError(f"与客户端的连接中断: {e}") from e

    def close(self):
        try:
            self.ws.close()
        except Exception:
            pass

    def cmd(self, text, ticks=5):
        r = self.call("command", command=text, ticks=ticks)
        return "\n".join(l.get("text", "") for l in (r.get("output") or []))

    def freeze(self):
        return self.call("time.freeze", full=True)

    def unfreeze(self):
        return self.call("time.unfreeze")

    def step(self, n):
        return self.call("time.step", ticks=n)

    def block(self, x, y, z):
        return self.call("block", x=x, y=y, z=z)

    def entities(self, type=None, radius=96, limit=400):
        p = {"radius": radius, "limit": limit}
        if type:
            p["type"] = type
        return self.call("entities", **p)

    def tp(self, x, y, z):
        return self.call("teleport", x=x, y=y, z=z)

    def world_list(self):
        return self.call("world.list")

    def world_create(self, name, **kw):
        return self.call("world.create", name=name, **kw)

    def world_join(self, name):
        return self.call("world.join", name=name)

    def wait_ready(self, timeout_s=600):
        start = time.time()
        last = None
        while time.time() - start < timeout_s:
            try:
                st = self.call("status")
                if st.get("ready") and st.get("state") in ("title", "in-world"):
                    return st
                last = st.get("state")
            except GameLostError:
                raise
            except Exception as e:  # noqa
                last = str(e)
            time.sleep(1)
        raise RuntimeError(f"客户端 {timeout_s}s 内未就绪 (最后状态: {last})")

    def quit(self):
        return self.call("quit")


def connect_retry(timeout_s=900):
    start = time.time()
    last = None
    while time.time() - start < timeout_s:
        mc = None
        try:
            mc = MC()
            mc.world_list()
            mc.wait_ready(max(30, timeout_s - (time.time() - start)))
            return mc
        except Exception as e:  # noqa
            last = e
            if mc:
                mc.close()
            time.sleep(3)
    raise RuntimeError(f"MCTest not reachable: {last}")


# --------------------------------------------------------------------------- parsing
def snbt_int(nbt, key):
    # 26.x 方块实体 NBT 键为 PascalCase 且数值常带类型后缀 (如 RequiredPlayerRange:4s)
    m = re.search(re.escape(key) + r":\s*(-?\d+)[bBsSlLfFdD]?(?=$|[,}\]])", nbt or "", re.IGNORECASE)
    return int(m.group(1)) if m else None


def parse_entities(mc, radius=160):
    r = mc.entities(radius=radius)
    out = []
    for e in r.get("entities", []):
        it = e.get("item") or {}
        pos = e.get("position") or [None, None, None]
        out.append({
            "id": e.get("type", "?"),
            "y": pos[1],
            "item": (it.get("item", "?"), int(it.get("count", 0))) if it else None,
        })
    return out


def expand_coords(text, origin):
    """把命令中的 {oy<N>} 占位符替换为刷怪区基准 y + N (N 可省略/为负)."""
    def repl(m):
        return str(origin[1] + int(m.group(1) or "0"))
    return re.sub(r"\{oy([+-]?\d*)\}", repl, text)


# --------------------------------------------------------------------------- spec loading
# 类别文件夹顺序 (对应 FEATURES.md 章节), 同类别内按文件名排序
CATEGORY_ORDER = ["mob_griefing", "game_rule", "better_spawner", "enchantment",
                  "stackable_item", "loot_table", "mob_activity", "recipes"]


def load_specs(directory=HERE):
    """扫描 <directory>/<类别>/test_*.py, 收集每个文件的 SPEC_ON / SPEC_OFF.

    每个类别一个文件夹, 每个测试项目一个文件; 文件可只定义其中一个相位.
    返回 (specs_on, specs_off) 两个列表, 顺序决定测试原点分配.
    """
    if directory not in sys.path:
        sys.path.insert(0, directory)
    cats = [c for c in CATEGORY_ORDER if os.path.isdir(os.path.join(directory, c))]
    cats += [c for c in sorted(os.listdir(directory))
             if c not in cats and os.path.isdir(os.path.join(directory, c))
             and not c.startswith(("_", ".")) and c != "__pycache__"]
    specs_on, specs_off = [], []
    for cat in cats:
        cat_dir = os.path.join(directory, cat)
        for fn in sorted(os.listdir(cat_dir)):
            if not (fn.startswith("test_") and fn.endswith(".py")):
                continue
            mod_name = f"et_{cat}_{fn[:-3]}"
            spec_mod = importlib.util.spec_from_file_location(mod_name, os.path.join(cat_dir, fn))
            mod = importlib.util.module_from_spec(spec_mod)
            spec_mod.loader.exec_module(mod)
            for attr, bucket in (("SPEC_ON", specs_on), ("SPEC_OFF", specs_off)):
                spec = getattr(mod, attr, None)
                if spec:
                    spec = dict(spec)
                    spec.setdefault("id", fn[:-3])
                    spec["_file"] = f"{cat}/{fn}"
                    bucket.append(spec)
    return specs_on, specs_off


# --------------------------------------------------------------------------- world setup
def setup_world(mc, world_name):
    # 每个相位都用全新世界, 避免上一轮残留 (死亡残留/旧方块/旧实体)
    worlds = mc.world_list().get("worlds", [])
    target = next((w for w in worlds if w.get("name") == world_name), None)
    if target:
        mc.call("world.delete", name=target["levelId"])
    mc.world_create(world_name, flat=True, gamemode="creative",
                    difficulty="hard", cheats=True, structures=False)
    grass_y = None
    for y in range(-40, -65, -1):
        b = mc.block(0, y, 0)
        if b.get("id") == "minecraft:grass_block":
            grass_y = y
            break
    if grass_y is None:
        for y in range(-40, -65, -1):
            b = mc.block(0, y, 0)
            if b.get("id") not in ("minecraft:air", "minecraft:cave_air", "minecraft:void_air"):
                grass_y = y
                break
    if grass_y is None:
        raise RuntimeError("could not detect superflat surface")
    base_y = grass_y + 1
    mc.cmd(f"setworldspawn 0 {base_y} 0")
    mc.cmd("gamerule keep_inventory true")
    mc.cmd("gamerule immediate_respawn true")
    mc.cmd("gamerule random_tick_speed 3")
    # 关闭自然生成: 超平坦世界会不断自然刷出史莱姆, 干扰实体计数与箭矢命中断言;
    # 需要自然生成的测试 (GHAST_ROOF 地狱恶魂/僵尸猪灵) 在各自 spec 内重新开启
    mc.cmd("gamerule minecraft:spawn_mobs false")
    mc.tp(-4, base_y, -4)
    return base_y, grass_y


# --------------------------------------------------------------------------- live display
class Task:
    def __init__(self, spec, loader=None):
        self.loader = loader
        self.id = spec["id"]
        self.title = spec.get("title", "")
        self.total = max((ev["tick"] for ev in spec.get("timeline", [])), default=0)
        self.tick = 0
        self.status = "pending"
        self.passed = 0
        self.failed = 0
        self.error = None
        self.skipped = False
        self.skip_reason = ""


def _disp_width(s):
    return sum(2 if unicodedata.east_asian_width(c) in "WF" else 1 for c in s)


def _pad(s, w):
    return s + " " * max(0, w - _disp_width(s))


class Display:
    def __init__(self, tasks):
        self.tasks = tasks
        self.lock = threading.Lock()
        self.frame = 0
        self._stop = False
        self._started = False
        self.title_w = max((_disp_width(t.title) for t in tasks), default=0)
        self.thread = threading.Thread(target=self._loop, daemon=True)

    def start(self):
        self.thread.start()

    def _loop(self):
        while not self._stop:
            with self.lock:
                self._render()
            self.frame += 1
            time.sleep(0.1)

    def _line(self, t):
        pref = f"{t.loader:<9} " if t.loader else ""
        name = f"{pref}{t.id:<14} {_pad(t.title, self.title_w)}"
        if t.status == "running":
            pct = (t.tick / t.total * 100) if t.total else 100.0
            w = 12
            filled = int(w * pct / 100)
            bar = "█" * filled + "░" * (w - filled)
            return (f"{GREEN}{SPINNER[self.frame % len(SPINNER)]}{RESET} {name}  "
                    f"{bar} {pct:5.1f}%  tick {t.tick}/{t.total}")
        if t.status == "done":
            return f"{GREEN}✔{RESET} {name}  {t.passed}/{t.passed + t.failed} 通过"
        if t.status == "skipped":
            return f"{DIM}⊘ {name}  跳过: {t.skip_reason}{RESET}"
        if t.status == "error":
            return f"{RED}✘{RESET} {name}  {t.error or '失败'}"
        return f"{DIM}○ {name}{RESET}"

    def _render(self):
        lines = [self._line(t) for t in self.tasks]
        if not lines:
            return
        if not self._started:
            sys.stdout.write("\n".join(lines) + "\n")
            self._started = True
        else:
            sys.stdout.write(f"\033[{len(lines)}F" + "".join(l + "\033[K\n" for l in lines))
        sys.stdout.flush()

    def stop(self):
        self._stop = True
        self.thread.join(timeout=2)
        with self.lock:
            self._render()


# --------------------------------------------------------------------------- runner
class Runner:
    def __init__(self, mc, base_y, gap=10, loader=None, quiet=False):
        self.mc = mc
        self.base_y = base_y
        self.gap = gap
        self.loader = loader
        # 双端并行时关闭光标刷新的实时显示, 改为每个测试完成打印一行, 避免两个 Display 抢占 stdout
        self.quiet = quiet
        self.next_x = 0
        self.results = []
        self.test_summary = []
        self.task_logs = {}
        self.game_lost = None

    def allocate(self, spec):
        dx = spec.get("space", [1, 1, 1])[0]
        ox = self.next_x
        self.next_x += dx + self.gap
        return ox, self.base_y, 0

    def abs(self, origin, rel):
        return (origin[0] + rel[0], origin[1] + rel[1], origin[2] + rel[2])

    def place_blocks(self, spec, origin):
        placed, skipped = 0, 0
        for blk in spec.get("blocks", []):
            pos = self.abs(origin, blk["pos"])
            desired = blk["id"]
            base_id, _, state = desired.partition("[")
            state = state.rstrip("]")
            want_props = {}
            if state:
                for kv in state.split(","):
                    k, _, v = kv.partition("=")
                    want_props[k] = v
            cur = self.mc.block(*pos)
            cur_id = cur.get("id")
            cur_props = cur.get("properties") or {}
            ok = cur_id == base_id and all(cur_props.get(k) == v for k, v in want_props.items())
            if ok:
                skipped += 1
                continue
            self.mc.cmd(f"setblock {pos[0]} {pos[1]} {pos[2]} {desired}")
            placed += 1
        return placed, skipped

    def clear_area(self, spec, origin):
        sx, sy, sz = spec["space"]
        x, y, z = origin
        self.mc.cmd(f"fill {x} {y} {z} {x + sx - 1} {y + sy - 1} {z + sz - 1} air")

    def do_action(self, act, origin, ctx):
        a = act["a"]
        mc = self.mc
        if a == "cmd":
            mc.cmd(expand_coords(act["cmd"], origin), ticks=act.get("ticks", 3))
        elif a == "gamerule":
            val = str(act["value"]).lower() if isinstance(act["value"], bool) else str(act["value"])
            mc.cmd(f"gamerule {act['rule']} {val}")
        elif a == "summon":
            x, y, z = self.abs(origin, act["at"])
            nbt = act.get("nbt", "")
            mc.cmd(f'summon minecraft:{act["type"]} {x} {y} {z} {nbt}'.strip())
        elif a == "give":
            comps = act.get("comps", "")
            n = act.get("count", 1)
            item = act["item"] if ":" in act["item"] else "minecraft:" + act["item"]
            mc.cmd(f"give @s {item}{comps} {n}".strip())
        elif a == "damage":
            dtype = act.get("dtype", "genericKill")
            by = " by @s" if act.get("by_player") else ""
            mc.cmd(f"/damage @e[tag={act['tag']},limit=1] {act['amount']} {dtype}{by}".strip())
        elif a == "tp_rel":
            d = act["d"]
            mc.tp(origin[0] + d[0] + 0.5, origin[1] + d[1], origin[2] + d[2] + 0.5)
        elif a == "look_at_rel":
            d = act["d"]
            p = self.abs(origin, d)
            mc.call("lookAt", x=p[0], y=p[1], z=p[2])
        elif a == "select":
            item = act["item"] if ":" in act["item"] else "minecraft:" + act["item"]
            mc.call("selectItem", item=item)
        elif a == "use":
            # 弓弩蓄力消耗的是游戏刻, 冻结期间无法蓄力, 必须解冻后再使用
            mc.unfreeze()
            try:
                mc.call("useItem", ticks=act.get("ticks", 1))
            finally:
                mc.freeze()
            time.sleep(0.3)
        elif a == "use_on_rel":
            p = self.abs(origin, act["d"])
            mc.call("useOn", x=p[0], y=p[1], z=p[2], face=act.get("face", "up"))
        elif a == "interact":
            ents = mc.entities(type="minecraft:" + act["type"], radius=32)
            es = ents.get("entities") or []
            if not es:
                raise RuntimeError(f"interact: no entity of type {act['type']}")
            mc.call("interactEntity", id=es[0]["id"])
        elif a == "fill_rel":
            p1 = self.abs(origin, act["from"])
            p2 = self.abs(origin, act["to"])
            mc.cmd(f"fill {p1[0]} {p1[1]} {p1[2]} {p2[0]} {p2[1]} {p2[2]} {act['id']}")
        elif a == "setblock_rel":
            p = self.abs(origin, act["d"])
            mc.cmd(f"setblock {p[0]} {p[1]} {p[2]} {act['id']}")
        elif a == "tp_dim":
            # 维度旅行使用绝对坐标 (不受测试原点偏移影响)
            d = act["d"]
            mc.cmd(f"/execute in minecraft:{act['dim']} run tp @s {d[0]} {d[1]} {d[2]}")
            time.sleep(1.5)
        elif a == "break_rel":
            p = self.abs(origin, act["d"])
            mc.unfreeze()
            try:
                mc.call("breakBlock", x=p[0], y=p[1], z=p[2],
                        timeoutTicks=act.get("timeout", 400))
            finally:
                mc.freeze()
            time.sleep(0.4)
        elif a == "craft":
            item = act["item"] if ":" in act["item"] else "minecraft:" + act["item"]
            mc.unfreeze()
            try:
                mc.call("craft", item=item, times=act.get("times", 1))
                logs_craft = "ok"
            except Exception as ex:
                ctx["craft_error"] = str(ex)
                logs_craft = f"ERROR: {ex}"
            finally:
                mc.freeze()
            self.task_logs.setdefault("_craft", []).append(f"craft {item}: {logs_craft}")
            time.sleep(0.6)
        elif a == "craft2":
            # MCTest 的 craft RPC 对 2x2 配方返回 crafts=0 (静默失败),
            # 改为打开背包手动点击 2x2 合成格: 每格放 1 个相同物品,
            # 产物用 shift-click (QUICK_MOVE) 直接移入背包, 规避手拿放置的时序问题
            item = act["item"]
            full = item if ":" in item else "minecraft:" + item
            try:
                # baseline 会把玩家设为 creative, 创造背包是物品选择器没有 2x2 合成格,
                # 必须切回 survival 才能打开正常合成背包 (后续测试 baseline 会重设)
                mc.cmd("gamemode survival")
                time.sleep(0.3)
                mc.call("key", key="e", action="tap")
                time.sleep(0.5)
                snap = mc.call("snapshot")
                slots = (snap.get("container") or {}).get("slots") or []
                src = next((s["index"] for s in slots
                            if s.get("item") == full and s.get("container") == "Inventory"
                            and (s.get("containerSlot") or 0) <= 8), None)
                if src is None:
                    src = next((s["index"] for s in slots
                                if s.get("item") == full and s.get("container") == "Inventory"
                                and 9 <= (s.get("containerSlot") or 0) <= 35), None)
                if src is None:
                    raise RuntimeError(f"craft2: {full} not found in inventory")
                mc.call("clickSlot", index=src, button=0)
                time.sleep(0.2)
                for cell in (1, 2, 3, 4):
                    mc.call("clickSlot", index=cell, button=1)
                    time.sleep(0.2)
                time.sleep(0.3)
                snap2 = mc.call("snapshot")
                slots2 = (snap2.get("container") or {}).get("slots") or []
                result = next((s for s in slots2 if s.get("index") == 0), None)
                if result and result.get("item"):
                    # shift-click 产物直接移入背包
                    mc.call("clickSlot", index=0, button=0, clickType="QUICK_MOVE")
                    time.sleep(0.3)
                    snap3 = mc.call("snapshot")
                    slots3 = (snap3.get("container") or {}).get("slots") or []
                    placed = any(s.get("item") == result.get("item")
                                 and s.get("container") == "Inventory" for s in slots3)
                    logs_craft = f"result=yes placed={'yes' if placed else 'no'}"
                else:
                    logs_craft = "result=none"
                mc.call("closeScreen")
            except Exception as ex:
                logs_craft = f"ERROR: {ex}"
                try:
                    mc.call("closeScreen")
                except Exception:
                    pass
            self.task_logs.setdefault("_craft2", []).append(f"craft2 {full}: {logs_craft}")
            time.sleep(0.4)
        elif a == "realwait":
            mc.unfreeze()
            try:
                time.sleep(act["seconds"])
            finally:
                mc.freeze()
        elif a == "kill":
            mc.cmd(f"kill @e[type={act['type']}]")
        else:
            raise RuntimeError(f"unknown action {a}")

    def check_expect(self, exp, origin, ctx, spec, tick):
        e = exp["e"]
        mc = self.mc
        ok = False
        if e == "block":
            p = self.abs(origin, exp["pos"])
            b = mc.block(*p)
            desc = f"block{exp['pos']}"
            if "not_id" in exp:
                expected = "!" + str(exp["not_id"])
                actual = str(b.get("id"))
                ok = b.get("id") != exp["not_id"]
            else:
                expected = str(exp["id"])
                actual = str(b.get("id"))
                ok = b.get("id") == exp["id"]
        elif e == "blocks_in":
            exclude = set(exp.get("exclude") or [])
            include = set(exp.get("include") or [])
            cnt = 0
            for rel in exp["positions"]:
                p = self.abs(origin, rel)
                bid = mc.block(*p).get("id")
                if exclude:
                    if bid not in exclude:
                        cnt += 1
                elif include:
                    if bid in include:
                        cnt += 1
            desc = f"blocks_in({exp.get('label', len(exp['positions']))})"
            expected = f"{exp.get('min', 0)}..{exp.get('max') if exp.get('max') is not None else '∞'}"
            actual = str(cnt)
            ok = cnt >= exp.get("min", 0) and (exp.get("max") is None or cnt <= exp["max"])
        elif e == "nbt":
            p = self.abs(origin, exp["pos"])
            be = (mc.block(*p).get("blockEntity") or {}).get("nbt", "")
            val = snbt_int(be, exp["key"])
            desc = f"nbt{exp['pos']}.{exp['key']}"
            expected = str(exp["value"])
            actual = str(val)
            ok = val == exp["value"]
        elif e == "nbt_contains":
            p = self.abs(origin, exp["pos"])
            be = (mc.block(*p).get("blockEntity") or {}).get("nbt", "")
            desc = f"nbt{exp['pos']}contains"
            expected = exp["text"]
            actual = be[:140]
            ok = exp["text"] in be
        elif e == "entities":
            time.sleep(0.4)
            ents = parse_entities(mc)
            want_type = exp["type"]
            if not want_type.startswith("minecraft:"):
                want_type = "minecraft:" + want_type
            if exp.get("min_y") is not None:
                sel = [x for x in ents if x["id"] == want_type and x["y"] is not None
                       and x["y"] >= exp["min_y"]]
            else:
                sel = [x for x in ents if x["id"] == want_type]
            desc = f"entities({want_type}{',y>=' + str(exp['min_y']) if exp.get('min_y') is not None else ''})"
            expected = f"{exp.get('min', 0)}..{exp.get('max') if exp.get('max') is not None else '∞'}"
            actual = str(len(sel))
            ok = len(sel) >= exp.get("min", 0) and (exp.get("max") is None or len(sel) <= exp["max"])
        elif e == "item_entities":
            time.sleep(0.4)
            ents = parse_entities(mc)
            drops = {}
            for x in ents:
                if x["item"]:
                    iid, c = x["item"]
                    drops[iid] = drops.get(iid, 0) + c
            desc = "item_entities"
            ok = True
            expected = " ".join(f"{i}>={c}" for i, c in exp["items"])
            actual = str(drops)
            for iid, min_c in exp["items"]:
                full = "minecraft:" + iid if not iid.startswith("minecraft:") else iid
                if drops.get(full, 0) < min_c:
                    ok = False
            if exp.get("max_total") is not None and sum(drops.values()) > exp["max_total"]:
                ok = False
            for iid in exp.get("forbid") or []:
                full = "minecraft:" + iid if not iid.startswith("minecraft:") else iid
                if drops.get(full, 0) > 0:
                    ok = False
        elif e == "cmd_count":
            out = mc.cmd(expand_coords(exp["cmd"], origin), ticks=exp.get("ticks", 3))
            cnt = len(re.findall(exp["pattern"], out))
            desc = f"cmd_count({exp['cmd'][:36]})"
            expected = f"{exp.get('min', 0)}..{exp.get('max') if exp.get('max') is not None else '∞'}"
            actual = str(cnt)
            ok = cnt >= exp.get("min", 0) and (exp.get("max") is None or cnt <= exp["max"])
        elif e == "entity_data":
            out = mc.cmd(f"data get entity {exp['selector']} {exp['key']}")
            # data get 输出形如 "Player472拥有以下实体数据：74" 或 "74 (XpTotal)",
            # 玩家名可能含数字 (如 Player472), 键名在中文本地化下可能不带括号,
            # 因此取输出中的最后一个数值 (数值始终位于键名之前或行尾)
            nums = re.findall(r"(-?\d+(?:\.\d+)?)", out)
            val = float(nums[-1]) if nums else None
            desc = f"{exp['selector']}.{exp['key']}"
            expected = f"{exp['op']}{exp['value']}"
            actual = str(val)
            ok = val is not None
            if ok:
                v, t = val, float(exp["value"])
                op = exp["op"]
                ok = (v == t if op == "==" else v != t if op == "!=" else
                      v >= t if op == ">=" else v <= t if op == "<=" else
                      v > t if op == ">" else v < t)
        elif e == "cmd":
            out = mc.cmd(expand_coords(exp["cmd"], origin), ticks=exp.get("ticks", 3))
            desc = f"cmd({exp['cmd'][:44]})"
            expected = f"contains '{exp['contains']}'"
            actual = out[:160].replace("\n", " | ")
            ok = exp["contains"] in out
        elif e == "cmd_not":
            out = mc.cmd(expand_coords(exp["cmd"], origin), ticks=exp.get("ticks", 3))
            desc = f"cmd_not({exp['cmd'][:44]})"
            expected = f"lacks '{exp['contains']}'"
            actual = out[:160].replace("\n", " | ")
            ok = exp["contains"] not in out
        else:
            raise RuntimeError(f"unknown expect {e}")
        self.results.append({
            "test": spec["id"], "tick": tick, "check": desc,
            "expected": expected, "actual": actual, "ok": ok,
        })
        return ok

    def run_test(self, spec, task):
        origin = self.allocate(spec)
        logs = self.task_logs.setdefault(spec["id"], [])
        logs.append(f"=== {spec['id']} {spec.get('title','')} origin={origin} ===")
        if spec.get("skip"):
            reason = spec["skip"]
            task.status = "skipped"
            task.skipped = True
            task.skip_reason = reason
            logs.append(f"{spec['id']}: SKIP {reason}")
            self.test_summary.append({
                "id": spec["id"], "title": spec.get("title", ""),
                "checks": 0, "passed": 0, "failed": 0, "skipped": True,
                "ticks": 0, "origin_x": None,
            })
            return True
        self.mc.freeze()
        self.clear_area(spec, origin)
        # 测试世界里的所有非玩家实体一律清空, 避免上一轮运行残留干扰
        self.mc.cmd("kill @e[type=!player]")
        placed, skipped = self.place_blocks(spec, origin)
        logs.append(f"blocks placed={placed} skipped={skipped}")
        # 每个测试开始前恢复玩家/世界基线, 保证测试互不污染
        self.mc.cmd("gamerule random_tick_speed 3")
        self.mc.cmd("gamerule minecraft:spawn_mobs false")
        self.mc.cmd("gamemode creative")
        self.mc.cmd("effect clear @s")
        self.mc.cmd("clear @s")
        timeline = sorted(spec.get("timeline", []), key=lambda ev: ev["tick"])
        cur = 0
        passed = failed = 0
        task.status = "running"
        try:
            for ev in timeline:
                t = ev["tick"]
                if t > cur:
                    self.mc.step(t - cur)
                    cur = t
                    task.tick = cur
                for exp in ev.get("expect", []):
                    if self.check_expect(exp, origin, {}, spec, t):
                        passed += 1
                    else:
                        failed += 1
                    task.passed, task.failed = passed, failed
                for act in ev.get("actions", []):
                    self.do_action(act, origin, {})
        finally:
            try:
                self.mc.cmd("gamerule random_tick_speed 3")
                self.mc.cmd("gamerule minecraft:spawn_mobs false")
                self.mc.cmd("gamemode creative")
                self.mc.cmd("effect clear @s")
                self.mc.cmd("kill @e[type=item]")
                self.mc.cmd("kill @e[type=experience_orb]")
            except Exception:
                pass
        self.test_summary.append({
            "id": spec["id"], "title": spec.get("title", ""),
            "checks": passed + failed, "passed": passed, "failed": failed, "skipped": False,
            "ticks": cur, "origin_x": origin[0],
        })
        logs.append(f"{spec['id']}: passed={passed} failed={failed} ticks={cur}")
        if failed == 0:
            task.status = "done"
        else:
            task.status = "error"
            task.error = f"{failed} 项检查失败"
        return failed == 0

    def run_all(self, specs):
        tasks = [Task(s, self.loader) for s in specs]
        display = None if self.quiet else Display(tasks)
        if display:
            display.start()
        for i, (spec, task) in enumerate(zip(specs, tasks)):
            try:
                self.run_test(spec, task)
            except GameLostError as e:
                task.status = "error"
                task.error = "客户端已退出"
                self.task_logs.setdefault(spec["id"], []).append(f"{spec['id']} GAME LOST: {e}")
                self.test_summary.append({
                    "id": spec["id"], "title": spec.get("title", ""),
                    "checks": task.passed + task.failed, "passed": task.passed,
                    "failed": -1, "ticks": task.tick, "origin_x": None, "error": str(e),
                })
                self.game_lost = str(e)
                for t2, s2 in zip(tasks[i + 1:], specs[i + 1:]):
                    t2.status = "error"
                    t2.error = "未执行：客户端已退出"
                    self.test_summary.append({
                        "id": s2["id"], "title": s2.get("title", ""),
                        "checks": 0, "passed": 0, "failed": -1, "ticks": 0,
                        "origin_x": None, "error": "未执行：客户端已退出",
                    })
                break
            except Exception as e:  # noqa
                task.status = "error"
                task.error = str(e)
                self.task_logs.setdefault(spec["id"], []).append(f"{spec['id']} EXCEPTION: {e}")
                self.test_summary.append({
                    "id": spec["id"], "title": spec.get("title", ""),
                    "checks": task.passed + task.failed, "passed": task.passed,
                    "failed": -1, "ticks": task.tick, "origin_x": None, "error": str(e),
                })
        try:
            self.mc.cmd("kill @e[type=item]")
        except Exception:
            pass
        if display:
            display.stop()
        else:
            # 并行模式下实时显示已关闭, 这里补打每个测试的最终结果
            for t in tasks:
                pref = f"{t.loader:<9} " if t.loader else ""
                if t.status == "skipped":
                    print(f"{DIM}⊘ {pref}{t.id:<14} 跳过: {t.skip_reason}{RESET}")
                elif t.status == "error":
                    print(f"{RED}✘ {pref}{t.id:<14} {t.error or '失败'}{RESET}")
                else:
                    print(f"{GREEN}✔ {pref}{t.id:<14} {t.passed}/{t.passed + t.failed} 通过{RESET}")
        return self.test_summary

    def print_error_details(self):
        for l in self.task_logs.get("_craft", []):
            print("[craft]", l)
        for l in self.task_logs.get("_craft2", []):
            print("[craft2]", l)
        bad = [r for r in self.test_summary
               if r["failed"] != 0 and not str(r.get("error", "")).startswith("未执行")]
        for r in bad:
            tid = r["id"]
            print(f"\n---------- {tid} 任务日志 ----------")
            for l in self.task_logs.get(tid, []):
                print(l)
            fails = [c for c in self.results if c["test"] == tid and not c["ok"]]
            if fails:
                print(f"{'刻':>5}  {'检查':<36}{'期望':<30}{'实际':<44}")
                for c in fails:
                    print(f"{c['tick']:>5}  {c['check']:<36}{c['expected']:<30}{c['actual']:<44}")
