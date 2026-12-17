# EasyTweak 代码审查报告

- 审查日期：2026-12-17
- 审查对象：`v2.0+mc26.1.2` 分支当前代码（31 个 mixin：common 22 / fabric 5 / neoforge 4；配置系统；事件处理器；补丁 JSON；构建脚本）
- 功能基准：`FEATURES.md`（用户确认当前代码已正确实现功能）
- 源码基准：Minecraft 26.1.2 官方映射反编译源码（mc-source / vineflower）、NeoForge 26.1.2.130 patched 源码（`neoforge/build/moddev/artifacts/minecraft-patched-26.1.2.130-sources.jar`）、原版资源（`vanilla-26.1.2-1-merged.jar`）；关键调用点另经 `javap` 字节码复核。
- 结论分级：**A = 应修改（功能边界）**，**B = 应修改（与 FEATURES 行为不符）**，**C = 可精简**，**D = 性能/健壮性**，**E = 语义澄清**。

---

## 一、总体结论

1. 当前架构已满足 FEATURES.md 的三项技术要求：
   - **条件注入**：`MixinConfigPlugin.shouldApplyMixin` → `LaunchConfig`，按"配置值 ≠ 默认值 → 注入对应 `mixinPackage`"决定注入集；
   - **每个功能独立的 mixin 文件夹**：31 个 mixin 与 26 个配置项的映射完整、无孤儿，未开启功能的 mixin 确实不注入；
   - **配置仅启动期读取**：`LaunchConfig.initialize()` 在 Mixin 阶段完成，运行时读取冻结快照。
2. 全部注入点经 MC 原版与 NeoForge patched 源码逐一核对，**真实存在、签名匹配、两端拆分正确**。NeoForge 的三处行为差异（`checkSpawnPositionSpawner`、`getExpDrop`、`createResultInternal`）均已被正确区分处理。
3. 发现 2 个功能边界问题（A1/A2）、2 个与 FEATURES.md 行为不符的问题（B1/B2），以及若干可精简与性能项。

---

## 二、注入点核对总表

| 功能配置项 | mixin 包 | 注入点（MC 26.1.2） | 核对结果 |
|---|---|---|---|
| Disable_Enderman_Pick_Up | mobGriefing.endermanPickUp | `EnderMan$EndermanTakeBlockGoal.canUse` HEAD cancel | ✅ |
| Disable_Creeper_Griefing | mobGriefing.creeperGriefing | `Creeper.explodeCreeper` → `ServerLevel.explode(…,F,ExplosionInteraction)` index=5（字节码 owner 已核实为 ServerLevel） | ✅ |
| Disable_Ghast_Griefing | mobGriefing.ghastGriefing | `LargeFireball.onHit` → `Level.explode(…,F,Z,ExplosionInteraction)` index=6 | ✅ |
| Disable_Zombie_Break_Door | mobGriefing.zombieBreakDoor | `Zombie.setCanBreakDoors` 的 `GoalSelector.addGoal` + `canBreakDoors()` HEAD cancel | ✅ |
| Disable_Nether_Portal_Spawning_Zombified_Piglin | gameRule.portalPiglin | `NetherPortalBlock.randomTick` HEAD cancel（该方法仅含猪灵生成） | ✅ |
| Disable_Bat_Spawning | gameRule.batSpawning | `Bat.checkBatSpawnRules` HEAD cancel | ✅ |
| Disable_Ghast_Spawning_Above_Bedrock | gameRule.ghastAboveBedrock | `Ghast.checkGhastSpawnRules` HEAD cancel（y≥128） | ✅ |
| Disable_Trample | gameRule.trample | `FarmlandBlock.fallOn` HEAD cancel | ⚠️ 见 B1 |
| Fast_Budding_Amethyst | gameRule.fastAmethyst | `BuddingAmethystBlock.randomTick` HEAD cancel | ⚠️ 见 B2 |
| Superb_Medical_Skill | gameRule.superbMedical | `ZombieVillager.mobInteract` ModifyConstant 2401/3600 → 80..200 刻 | ✅ |
| Disable_Piglin_Zombify | mobActivity.piglinZombify | `AbstractPiglin.isConverting` HEAD cancel（仅两处调用者：转化计时、音效） | ✅ |
| Creeper_Attack_Snow_Golem | mobActivity.creeperSnowGolem | `Creeper.registerGoals` TAIL 追加目标选择器 + `Mob.targetSelector` Accessor | ✅ |
| Player_Range…Spawner_Count（7 项） | betterSpawner.customParams | `BaseSpawner.<init>/load` 改字段 + `serverTick` 的 `ValueInput.read("Pos")` WrapOperation | ⚠️ 见 E1 |
| No_Experience | betterSpawner.noExperience | Fabric: `SpawnerBlock.spawnAfterBreak` 参数 dropExperience；NeoForge: `SpawnerBlock.getExpDrop` HEAD 置 0（NeoForge 已把经验移入 getExpDrop，修 MC-273642） | ✅ |
| Disable_Light_Restriction | betterSpawner.lightRestriction（+spawnCheckNeoForge） | common: `SpawnPlacements.checkSpawnRules` WrapOperation（两端调用点均保留）；Fabric 另有 `Mob.checkSpawnRules` WrapOperation（NeoForge 已移走该调用） | ✅ / E2 |
| Disable_Fluid_Restriction | betterSpawner.fluidRestriction（+spawnCheckNeoForge） | Fabric: `Mob.checkSpawnObstruction` WrapOperation；NeoForge: `EventHooks.checkSpawnPositionSpawner` WrapOperation | ✅ / D2 |
| Egg_Swap_Drop_Original | betterSpawner.eggSwap | `SpawnEggItem.useOn` 在 `Spawner.setEntityId` 调用点前掉原蛋 + `BaseSpawner.nextSpawnData` Accessor | ✅ |
| Never_Expensive | enchantment.neverExpensive | Fabric: `AnvilMenu.createResult`；NeoForge: `createResultInternal`（`Mth.clamp(JJJ)` / `calculateIncreasedRepairCost` 调用点均在） | ⚠️ C2 冗余注入 |
| Better_Mending | enchantment.betterMending | Fabric: `hurtAndBreak(I,ServerLevel,ServerPlayer,Consumer)`；NeoForge: `hurtAndBreak(I,ServerLevel,LivingEntity,Consumer)`（ServerPlayer 重载仅委托，已核实） | ✅ |
| Real_Infinity | enchantment.realInfinity（+registry.patches） | `Player.getProjectile` RETURN 注入（BowItem/CrossbowItem 均调用，弩同样生效） | ⚠️ A1 |
| Disable_Enchantments_Conflict / Better_Crossbow / Recipes 2 项 | registry.patches | `FileToIdConverter.listMatchingResources` RETURN 替换（唯一调用点 `ResourceManagerRegistryLoadTask.load`，前缀 recipe/enchantment） | ⚠️ A1/A2/C1/C3 |
| Drop_Player_Head / Drop_Spawner_Itself / Mob_Drop_Spawn_Egg / LootTable 3 项 | （无 mixin，事件实现） | Fabric API `LootTableEvents.MODIFY` + `ServerLivingEntityEvents.AFTER_DEATH`；NeoForge `LootTableLoadEvent` + `LivingDeathEvent` | ✅ |

---

## 三、问题清单

### A1. `Real_Infinity` 单开时隐含移除"无限-修补"互斥（违反互不影响）

**原因**

原版互斥由 `infinity.json` 的 `exclusive_set` 单侧声明（原版 `mending.json` 没有 `exclusive_set` 字段）：

```json
// vanilla jar: data/minecraft/enchantment/infinity.json（mc 26.1.2）
"exclusive_set": "#minecraft:exclusive_set/bow",
"supported_items": "#minecraft:enchantable/bow",
"effects": { "minecraft:ammo_use": [ { "effect": {"type":"minecraft:set","value":0.0},
  "requirements": {"condition":"minecraft:match_tool","predicate":{"items":"minecraft:arrow"}} } ] }
```

```json
// vanilla jar: data/minecraft/tags/enchantment/exclusive_set/bow.json
{ "values": [ "minecraft:infinity", "minecraft:mending" ] }
```

`Enchantment.areCompatible` 是**双向检查**（mc 26.1.2 反编译 L166-168）：

```java
// net.minecraft.world.item.enchantment.Enchantment#areCompatible  L166-168
public static boolean areCompatible(final Holder<Enchantment> enchantment, final Holder<Enchantment> other) {
    return !enchantment.equals(other) && !enchantment.value().exclusiveSet.contains(other)
        && !other.value().exclusiveSet.contains(enchantment);
}
```

而本模组补丁删除了 `exclusive_set`，注入条件是"互斥开关 **或** 真无限"：

```java
// common/src/main/java/com/dearxuan/easytweak/util/RegistryPatches.java  L56-59
for (String name : conflictPatched) {
    // 无限附魔补丁同时承载 Real_Infinity (特殊箭矢不消耗), 需一并注入
    boolean enabled = ConfigManager.get().Enchantment.Disable_Enchantments_Conflict
            || ("infinity".equals(name) && ConfigManager.get().Enchantment.Real_Infinity);
    injectPatch(resources, "enchantment/" + name + ".json", "enchantment/" + name + ".json", enabled);
}
```

补丁文件（无 `exclusive_set`，且 `supported_items` 扩到弩、`ammo_use` 改用箭矢 tag）：

```json
// common/src/main/resources/assets/easytweak/patches/enchantment/infinity.json
"effects": { "minecraft:ammo_use": [ { "effect": {"type":"minecraft:set","value":0.0},
  "requirements": {"condition":"minecraft:match_tool","predicate":{"items":"#minecraft:arrows"}} } ] },
"supported_items": "#easytweak:bow_crossbow"
```

**可能的影响**

只开 `Real_Infinity`、不开 `Disable_Enchantments_Conflict` 时，`infinity.exclusiveSet` 变为空集 → `areCompatible(infinity, mending)` 返回 true → **"无限与经验修补不再互斥"被隐式开启**。这违背 FEATURES.md 第 2 条验收标准（开关其中一个功能不得影响其他功能）。影响范围精确为这一对互斥（`exclusive_set/bow` tag 只含 infinity 与 mending 两个成员）。

**修复方案**

把 infinity 补丁承载的三处修改拆开归属：`supported_items`（附弩）→ `Better_Crossbow || Real_Infinity`；`ammo_use` tag（特殊箭不消耗）→ `Real_Infinity`；删除 `exclusive_set` → 仅 `Disable_Enchantments_Conflict`。静态 JSON 无法表达组合，建议直接采用 C3 的"运行时读原版 JSON 后按开关增删字段"方案，一次解决。

---

### A2. `Better_Crossbow` 文案承诺"无限附弩"，实现却挂在 `Real_Infinity` 上（功能边界交叉）

**原因**

`RegistryPatches.overrideEnchantments` 中，弓类附魔附弩的补丁分属两个开关：

```java
// common/src/main/java/com/dearxuan/easytweak/util/RegistryPatches.java  L40-66（节选）
public static Map<Identifier, Resource> overrideEnchantments(Map<Identifier, Resource> resources) {
    if (!ConfigManager.get().Enchantment.Disable_Enchantments_Conflict
            && !ConfigManager.get().Enchantment.Better_Crossbow
            && !ConfigManager.get().Enchantment.Real_Infinity) {
        return resources;
    }
    ...
    // L56-59: infinity 补丁由 Disable_Enchantments_Conflict || Real_Infinity 控制（见 A1）
    ...
    for (String name : new String[]{"power", "punch", "flame"}) {   // L61-64
        injectPatch(resources, "enchantment/" + name + ".json", "enchantment/" + name + ".json",
                ConfigManager.get().Enchantment.Better_Crossbow);
    }
}
```

power/punch/flame 补丁只改 `supported_items`（diff 已核实）：

```json
// common/src/main/resources/assets/easytweak/patches/enchantment/power.json（power/punch/flame 同）
"supported_items": "#easytweak:bow_crossbow"
```

```json
// common/src/main/resources/data/easytweak/tags/item/bow_crossbow.json
{ "values": [ "#minecraft:enchantable/bow", "#minecraft:enchantable/crossbow" ] }
```

而 UI 文案（FEATURES.md §四 与 lang 同步）承诺四种附魔都可附弩：

```json
// common/src/main/resources/assets/easytweak/lang/zh_cn.json  L73-74
"easytweak.Enchantment.Better_Crossbow": "强化弩",
"easytweak.Enchantment.Better_Crossbow.tooltip": "力量、冲击、火焰附加、无限四种附魔可以附加在弩上, 并在弩射击时生效",
```

**可能的影响**

- 只开 `Better_Crossbow`：力量/冲击/火焰附加可附弩，但**无限不能附弩**——UI 文案与 FEATURES.md 均被违背；
- 只开 `Real_Infinity`：无限可附弩（越权承载了 Better_Crossbow 的职责），并连带 A1 的互斥问题；
- 弩射击时附魔生效无需额外处理：原版 `power.json` 的 `damage` effect 条件是 `entity_properties / direct_attacker / type #minecraft:arrows`，弩射出的箭同样命中该谓词，经 `supported_items` 解锁即可在弩上生效。

**修复方案**

与 A1 合并处理：infinity 的 `supported_items` 修改条件改为 `Better_Crossbow || Real_Infinity`；其余两处分属 `Real_Infinity` 与 `Disable_Enchantments_Conflict`。同时更新 `FEATURES.md`，把"无限附弩"的职责明确划给某一个开关（推荐 Better_Crossbow，因为它本来就是"附魔可附弩"的语义）。

---

### B1. "禁止踩踏耕地"顺带移除了摔落伤害（超出 FEATURES 范围）

**原因**

原版 `FarmlandBlock.fallOn` 除概率转泥土外，还通过 `super.fallOn` 触发摔落伤害：

```java
// net.minecraft.world.level.block.FarmlandBlock#fallOn  L109-119  (mc 26.1.2 反编译)
public void fallOn(final Level level, final BlockState state, final BlockPos pos, final Entity entity, final double fallDistance) {
    if (level instanceof ServerLevel serverLevel
        && level.getRandom().nextFloat() < fallDistance - 0.5
        && entity instanceof LivingEntity
        && (entity instanceof Player || serverLevel.getGameRules().get(GameRules.MOB_GRIEFING))
        && entity.getBbWidth() * entity.getBbWidth() * entity.getBbHeight() > 0.512F) {
        turnToDirt(entity, state, level, pos);
    }
    super.fallOn(level, state, pos, entity, fallDistance);   // ← 会触发摔落伤害
}
```

```java
// net.minecraft.world.level.block.Block#fallOn  L480-482  (mc 26.1.2 反编译)
public void fallOn(final Level level, final BlockState state, final BlockPos pos, final Entity entity, final double fallDistance) {
    entity.causeFallDamage(fallDistance, 1.0F, entity.damageSources().fall());   // ← 摔落伤害在这里
}
```

而 mixin 从 HEAD 取消了整个方法：

```java
// common/src/main/java/com/dearxuan/easytweak/mixin/gameRule/trample/FarmlandMixin.java  L20-25
@Inject(method = "fallOn", at = @At("HEAD"), cancellable = true)
private void easytweak$noTrample(Level level, BlockState state, BlockPos pos, Entity entity, double fallDistance, CallbackInfo ci) {
    if (ConfigManager.get().GameRule.Disable_Trample) {
        ci.cancel();   // ← turnToDirt 与 super.fallOn 一并被跳过
    }
}
```

**可能的影响**

开启 `Disable_Trample` 后，实体落在耕地上**不再受到摔落伤害**（`causeFallDamage` 被跳过）。FEATURES.md 只要求"不再将耕地踩踏为泥土"。这是一个用户可感知的隐藏增益（例如从高处跳到农田无伤），也与其他"只禁破坏、保留伤害"的功能风格（如苦力怕爆炸保留伤害）不一致。

**修复方案**

把整方法 cancel 改为仅拦截 `turnToDirt` 调用：

```java
@Mixin(FarmlandBlock.class)
public class FarmlandMixin {
    @WrapOperation(
            method = "fallOn",
            at = @At(value = "INVOKE",
                     target = "Lnet/minecraft/world/level/block/FarmlandBlock;turnToDirt(Lnet/minecraft/world/entity/Entity;Lnet/minecraft/world/level/block/state/BlockState;Lnet/minecraft/world/level/Level;Lnet/minecraft/core/BlockPos;)V")
    )
    private void easytweak$noTrample(FarmlandBlock instance, Entity entity, BlockState state,
                                     Level level, BlockPos pos, Operation<Void> original) {
        if (!ConfigManager.get().GameRule.Disable_Trample) {
            original.call(instance, entity, state, level, pos);
        }
    }
}
```

摔落伤害与原版其余逻辑完整保留，仅不再转泥土。改后需补一条"跳落农田仍受摔落伤害"的黑盒测试用例。

---

### B2. 紫水晶母岩是 5 倍速生长，不是 FEATURES 写的"加倍"

**原因**

原版每个随机刻有 1/5 概率尝试生长：

```java
// net.minecraft.world.level.block.BuddingAmethystBlock#randomTick  L27-50  (mc 26.1.2 反编译)
protected void randomTick(final BlockState state, final ServerLevel level, final BlockPos pos, final RandomSource random) {
    if (random.nextInt(5) == 0) {        // ← 1/5 门限
        Direction growDirection = DIRECTIONS[random.nextInt(DIRECTIONS.length)];
        ... // 生长逻辑
    }
}
```

mixin 取消整个方法并复刻生长逻辑，但**去掉了 1/5 门限**（每个随机刻必定尝试生长）：

```java
// common/src/main/java/com/dearxuan/easytweak/mixin/gameRule/fastAmethyst/BuddingAmethystMixin.java  L27-53（节选）
@Inject(method = "randomTick", at = @At("HEAD"), cancellable = true)
private void easytweak$fastGrow(BlockState state, ServerLevel level, BlockPos pos, RandomSource random, CallbackInfo ci) {
    if (!ConfigManager.get().GameRule.Fast_Budding_Amethyst) {
        return;
    }
    Direction growDirection = easytweak$DIRECTIONS[random.nextInt(easytweak$DIRECTIONS.length)];
    ... // 与原版相同的生长逻辑，但无 nextInt(5) 门限
    ci.cancel();
}
```

而 FEATURES.md 与 tooltip 都写"加倍"：

```json
// common/src/main/resources/assets/easytweak/lang/zh_cn.json  L36
"easytweak.GameRule.Fast_Budding_Amethyst.tooltip": "紫水晶母岩生长紫水晶簇的速度加倍",
```

**可能的影响**

实际生长速度为原版的 **5 倍**（1/5 → 5/5），与文档承诺的"加倍"（2 倍）不符。属于文档-实现不一致：玩家按文档预期调参时会得到偏差 2.5 倍的产量。

**修复方案**

二选一（推荐方案 1）：

1. **实现真正的 ×2**：把 1/5 门限放宽到 2/5。最小改动是把 `random.nextInt(5) == 0` 的结果改为 `nextInt(5) < 2` 时通过，例如用 `@ModifyExpressionValue` 包装 `RandomSource.nextInt(I)` 调用，把返回值 0/1 都归一为 0：

```java
@ModifyExpressionValue(method = "randomTick",
        at = @At(value = "INVOKE", target = "Lnet/minecraft/util/RandomSource;nextInt(I)I"))
private int easytweak$doubledGate(int original) {
    // 仅作用于第一处 nextInt(5)：0 或 1 都视为通过门限 → 概率 1/5 → 2/5，速度 ×2
    return original <= 1 ? 0 : original;
}
```

2. **改文档**：FEATURES.md 与 lang 的"加倍"改为"大幅加快（约 5 倍）"，代码不动。

无论哪种，都应让文档、tooltip 与实测速率三者一致。

---

### C1. `mending.json` 补丁与原版定义完全相同（纯冗余）

**原因**

对 17 个补丁与原版定义做逐字段 JSON diff，结果：

```text
sharpness/smite/bane_of_arthropods/protection/fire_protection/blast_protection/
projectile_protection/depth_strider/frost_walker/multishot/piercing/riptide:
    diff fields = ['exclusive_set']           ← 仅删互斥，正确
infinity:  diff fields = ['effects', 'exclusive_set', 'supported_items']
power/punch/flame:  diff fields = ['supported_items']
mending:   diff fields = NONE (identical)    ← 与原版完全相同
```

原因在原版定义本身——26.1 的 `mending.json` 没有 `exclusive_set` 字段，"无限-修补"互斥完全由 infinity 一侧声明（见 A1 引用），因此 mending 无需补丁：

```json
// vanilla jar: data/minecraft/enchantment/mending.json（无 exclusive_set）
{ "anvil_cost": 4, "effects": { "minecraft:repair_with_xp": [
  { "effect": { "type": "minecraft:multiply", "factor": 2.0 } } ] },
  "max_cost": { "base": 75, "per_level_above_first": 25 }, "max_level": 1,
  "min_cost": { "base": 25, "per_level_above_first": 25 },
  "slots": [ "any" ], "supported_items": "#minecraft:enchantable/durability", "weight": 2 }
```

而 `RegistryPatches.conflictPatched` 仍包含它：

```java
// common/src/main/java/com/dearxuan/easytweak/util/RegistryPatches.java  L47-54
String[] conflictPatched = {
        "sharpness", "smite", "bane_of_arthropods",
        "protection", "fire_protection", "blast_protection", "projectile_protection",
        "depth_strider", "frost_walker",
        "infinity", "mending",          // ← mending 冗余
        "multishot", "piercing",
        "riptide"
};
```

**可能的影响**

无功能影响（注入一个与原版相同的定义等于无操作），但增加一个需要跟随版本维护的冗余文件，并误导读者以为修补侧也有互斥声明。

**修复方案**

删除 `common/src/main/resources/assets/easytweak/patches/enchantment/mending.json` 与 `conflictPatched` 数组中的 `"mending"` 条目。

---

### C2. `Never_Expensive` 的 `calculateIncreasedRepairCost` 注入无任何可观察效果（冗余）

**原因**

原版花费与修复惩罚的计算链（Fabric 与 NeoForge patched 相同，仅方法名不同）：

```java
// net.minecraft.world.inventory.AnvilMenu#createResult  L237-265  (mc 26.1.2 反编译)
int finalPrice = price <= 0 ? 0 : (int)Mth.clamp(tax + price, 0L, 2147483647L);   // ← 花费上限判断只用这里
this.cost.set(finalPrice);
...
if (namingCost == price && namingCost > 0) {
    if (this.cost.get() >= 40) { this.cost.set(39); }     // 纯改名分支
    this.onlyRenaming = true;
}
if (this.cost.get() >= 40 && !this.player.hasInfiniteMaterials()) {
    result = ItemStack.EMPTY;                              // ← "过于昂贵"判断：cost >= 40
}
...
if (!result.isEmpty()) {
    int baseCost = result.getOrDefault(DataComponents.REPAIR_COST, 0);
    ...
    if (namingCost != price || namingCost == 0) {
        baseCost = calculateIncreasedRepairCost(baseCost);  // ← REPAIR_COST 累积（baseCost*2+1）
    }
    result.set(DataComponents.REPAIR_COST, baseCost);       // ← REPAIR_COST 唯一后续用途：下一次合成的 tax
}
```

`REPAIR_COST` 在原版的唯一作用是参与下一次合成的 `tax`（`L130: tax += input.REPAIR_COST + addition.REPAIR_COST`），而 `tax + price` 在 `L237` 已被 mixin 的第一个注入钳到 ≤39：

```java
// common/src/main/java/com/dearxuan/easytweak/mixin/enchantment/neverExpensive/AnvilMenuMixin.java  L17-45
@ModifyArg(method = "createResult",
        at = @At(value = "INVOKE", target = "Lnet/minecraft/util/Mth;clamp(JJJ)J"), index = 0)
private long easytweak$cappedLevelCost(long original) {
    if (ConfigManager.get().Enchantment.Never_Expensive) {
        return AnvilCostHelper.capLevelCost(original);      // ← 已把最终花费钳到 39
    }
    return original;
}

@ModifyArg(method = "createResult",
        at = @At(value = "INVOKE",
                 target = "Lnet/minecraft/world/inventory/AnvilMenu;calculateIncreasedRepairCost(I)I"), index = 0)
private int easytweak$cappedRepairCost(int original) {      // ← 冗余
    if (ConfigManager.get().Enchantment.Never_Expensive) {
        return AnvilCostHelper.capRepairCost(original);
    }
    return original;
}
```

（`AnvilMenuNeoForgeMixin` 与 `AnvilCostHelper.capRepairCost` 同理。）

**可能的影响**

无。`capRepairCost` 只影响存入物品 `REPAIR_COST` 组件的数值，而该数值的所有下游用途（tax）都已被 `capLevelCost` 钳制，"过于昂贵"判断（`cost >= 40`）永远不会命中。保留它不产生任何行为差异，只是多一个注入点。

**修复方案**

删除两个 mixin 中的 `easytweak$cappedRepairCost` 注入与 `AnvilCostHelper.capRepairCost`，`Never_Expensive` 仅保留 `Mth.clamp` 一处注入（`AnvilCostHelper` 只剩 `capLevelCost`，可考虑内联后整个类删除）。

---

### C3. 17 个附魔补丁是"原版定义整文件拷贝减字段"，版本升级会静默过时

**原因**

补丁方式是整文件覆盖（`RegistryPatches.injectPatch` 把补丁 JSON 以原命名空间放进注册表资源 Map，替换原版定义）：

```java
// common/src/main/java/com/dearxuan/easytweak/util/RegistryPatches.java  L75-90（节选）
private static void injectPatch(Map<Identifier, Resource> resources, String patchPath, String registryPath, boolean enabled) {
    if (!enabled) {
        return;
    }
    PatchPackResources.ResourceHolder holder = PatchPackResources.readClasspathResource(PATCH_ROOT + patchPath);
    ...
    String namespace = patchPath.startsWith("recipes/") ? "easytweak" : "minecraft";
    Identifier id = Identifier.fromNamespaceAndPath(namespace, registryPath);
    resources.put(id, new Resource(PatchPackResources.INSTANCE, holder.supplier()));   // ← 同 key 覆盖
    ...
}
```

```java
// common/src/main/java/com/dearxuan/easytweak/util/PatchPackResources.java  L42-53
@Nullable
public static ResourceHolder readClasspathResource(String classpathPath) {
    try (InputStream stream = PatchPackResources.class.getResourceAsStream(classpathPath)) {
        if (stream == null) {
            return null;
        }
        byte[] bytes = stream.readAllBytes();      // ← 静态快照：MC 更新后不会跟随
        return new ResourceHolder(bytes);
    }
    ...
}
```

**可能的影响**

MC 小版本若调整附魔数值/效果（如 26.1→26.2 的爆炸公式变化、平衡性补丁），补丁 JSON 仍携带旧值覆盖原版，**功能静默劣化且无任何报错**。每次 MC 升级都要人工 diff 17 个文件。

**修复方案**

改为运行时转换：注入时不读本地静态快照，而是读取**原版加载到的 Resource 字节流** → 解析为 `JsonObject` → 按开关做最小修改（删除 `exclusive_set` 字段 / 替换 `supported_items` / 替换 `ammo_use` 的 `items` 谓词）→ 重新包装为 `Resource`。收益：补丁与原版定义永远同步，A1/A2 的开关组合也自然实现；`patches/enchantment/` 下 16 个互斥补丁文件可全部删除（配方补丁不受影响，保留静态文件）。

---

### C4. 死代码与残留

#### C4a. 平台抽象层四个类零引用

**原因**

`IPlatformHelper` / `Services` / `FabricPlatformHelper` / `NeoForgePlatformHelper` 在全部源码中的引用只有：自身定义、`AGENTS.md` 文档描述、以及 `build.gradle` 的 exclude 残留。全项目无任何 `Services.PLATFORM` 或 `IPlatformHelper` 调用点（grep 全量确认）。`Services` 的探测逻辑：

```java
// common/src/main/java/com/dearxuan/easytweak/platform/Services.java  L5-22（无调用者）
public static final IPlatformHelper PLATFORM = loadPlatformHelper();

private static IPlatformHelper loadPlatformHelper() {
    ClassLoader loader = Services.class.getClassLoader();
    String helperName = "com.dearxuan.easytweak.platform.NeoForgePlatformHelper";
    try {
        Class.forName("net.fabricmc.loader.api.FabricLoader", false, loader);
        helperName = "com.dearxuan.easytweak.platform.FabricPlatformHelper";
    } catch (ClassNotFoundException ignored) {
    }
    ...
}
```

```groovy
// build.gradle  L60 / L64 / L79 / L83（4 处残留）
exclude 'META-INF/services/com.dearxuan.easytweak.platform.IPlatformHelper'
```

**可能的影响**：无运行时影响；约 90 行死代码 + 每个产物 jar 中多打包 4 个类 + AGENTS.md 误导。

**修复方案**：删除 4 个类、build.gradle 4 处 exclude；同步更新 AGENTS.md 中"`IPlatformHelper` / `Services` 抽象"的描述（平台差异现已全部由 mixin json 拆分与事件处理器承担）。

#### C4b. `FabricServerEntryPoint` 空实现

**原因**

```java
// fabric/src/main/java/com/dearxuan/easytweak/server/FabricServerEntryPoint.java（全文）
public class FabricServerEntryPoint implements DedicatedServerModInitializer {
    @Override
    public void onInitializeServer() {
    }
}
```

```json
// fabric/src/main/resources/fabric.mod.json  L25-27
"server": [
    "com.dearxuan.easytweak.server.FabricServerEntryPoint"
],
```

**可能的影响**：无；仅多余的入口类。

**修复方案**：删除该类与 fabric.mod.json 的 `server` 入口声明（当前无任何服务端专用初始化需求）。

#### C4c. `BaseSpawnerMixin.applyConfig` 的"七参数全默认短路"不可达

**原因**

注入判定由 `LaunchConfig` 按值≠默认派生：

```java
// common/src/main/java/com/dearxuan/easytweak/config/LaunchConfig.java  L95-105（initialize 内）
Set<String> packages = new HashSet<>();
for (Map.Entry<String, Boolean> flag : parsed.enabled().entrySet()) {
    if (!flag.getValue()) {
        continue;
    }
    Entry entry = ENTRIES.get(flag.getKey());
    if (entry != null) {
        Collections.addAll(packages, entry.annotation().mixinPackage());   // 值≠默认 → 注入对应包
    }
}
startupPackages = Set.copyOf(packages);
```

而 mixin 内部又有一层短路：

```java
// common/src/main/java/com/dearxuan/easytweak/mixin/betterSpawner/customParams/BaseSpawnerMixin.java  L69-80
@Unique
private void easytweak$applyConfig() {
    ModConfig.BetterSpawner cfg = ConfigManager.get().BetterSpawner;
    if (cfg.Player_Range == 16
            && cfg.Max_Nearby == 6
            && cfg.Min_Delay == 200
            && cfg.Max_Delay == 800
            && cfg.Spawner_Range == 8
            && cfg.Spawner_Height == 3
            && cfg.Spawner_Count == 4) {
        return;    // ← 七项全默认时该 mixin 根本不会被注入，分支不可达
    }
    ...
}
```

**可能的影响**：无（防御性代码）；7 个数值项共用一个 mixin，只要任一项非默认就注入，注入后逐项写回（等于默认值的项写回原值，无副作用），此短路永远不会命中。

**修复方案**：删除短路（简单优先）；若想保留防御，加注释说明"仅防未来注入条件放宽后误覆写"。

#### C4d. `MixinConfigPlugin.shouldApplyMixin` 的前缀检查为死分支

**原因**

```java
// common/src/main/java/com/dearxuan/easytweak/mixin/MixinConfigPlugin.java  L45-46
public boolean shouldApplyMixin(String targetClassName, String mixinClassName) {
    boolean apply = LaunchConfig.shouldApplyMixin(mixinClassName);
```

```java
// common/src/main/java/com/dearxuan/easytweak/config/LaunchConfig.java  L130-142
public static boolean shouldApplyMixin(String mixinClassName) {
    initialize();
    if (!mixinClassName.startsWith(MIXIN_ROOT)) {
        return true;     // ← plugin 只作用于 package 为 com.dearxuan.easytweak.mixin 的本模组 json
    }
    ...
}
```

```json
// common/src/main/resources/easytweak.mixins.json  L4/L7（fabric/neoforge 同）
"package": "com.dearxuan.easytweak.mixin",
"plugin": "com.dearxuan.easytweak.mixin.MixinConfigPlugin",
```

**可能的影响**：无。三个 mixins.json 的 `package` 都固定为该前缀，插件只会收到本模组的 mixin 类名。

**修复方案**：删除 `LaunchConfig.shouldApplyMixin` 中的前缀分支；`MIXIN_ROOT` 常量与截取逻辑保留（用于匹配包名）。

#### C4e. 两个入口点的配置预热冗余

**原因**

```java
// common/src/main/java/com/dearxuan/easytweak/mixin/MixinConfigPlugin.java  L28-31
public void onLoad(String mixinPackage) {
    LaunchConfig.initialize();      // ← Mixin 阶段已初始化（幂等）
    ...
}
```

```java
// fabric/src/main/java/com/dearxuan/easytweak/FabricEntryPoint.java  L9-13
public void onInitialize() {
    // 提前加载配置, 确保依赖配置的功能生效
    ConfigManager.get();            // ← 冗余（但注释说明了意图）
    com.dearxuan.easytweak.FabricEventHandler.register();
}
```

```java
// neoforge/src/main/java/com/dearxuan/easytweak/NeoForgeEntryPoint.java  L12-16
@SubscribeEvent
public static void onCommonSetup(FMLCommonSetupEvent event) {
    // 提前加载配置, 确保依赖配置的功能生效
    ConfigManager.get();
}
```

**可能的影响**：无（`initialize()` 幂等，二次调用直接返回）。

**修复方案**：可选删除两处 `ConfigManager.get()`；若保留，属低成本防御，无需强求。

---

### C5. `LaunchConfig.isDirty()` 的 `enabled` 比较冗余

**原因**

`enabled` 完全由 `values` 与静态默认值派生：

```java
// common/src/main/java/com/dearxuan/easytweak/config/LaunchConfig.java  L228-235（parseFromDisk 内）
Object parsed = parseValue(text, entry.type(), key, entry.annotation(), warnings);
if (parsed == UNPARSEABLE) {
    invalid.add(key);
    parsed = defaultValue;
}
values.put(key, parsed);
enabled.put(key, !parsed.equals(defaultValue));    // ← 由 values 派生
```

```java
// common/src/main/java/com/dearxuan/easytweak/config/LaunchConfig.java  L114-121
public static boolean isDirty() {
    initialize();
    Parsed current = parseFromDisk(false);
    return !current.values().equals(startupParsed.values())
            || !current.invalid().equals(startupParsed.invalid())
            || !current.enabled().equals(startupParsed.enabled());    // ← 冗余
}
```

注意：`invalid` 比较必须保留（两条不同的原始文本可以解析为相同的 `values` 但不同的 `invalid`，例如 `abc` 与 `xyz` 都失败 → 同为默认值，但异常集合不同）；而 `values` 相同必然推出 `enabled` 相同（派生规则与 `ENTRIES` 默认值均为静态）。

**可能的影响**：无正确性影响，仅每次 `isDirty()` 多比较一张 map（结合 D1，每帧都会执行）。

**修复方案**：`isDirty()` 删除 `enabled` 比较（`Parsed.enabled` 字段保留，`initialize()` 派生注入包仍需要它）。

---

### D1. `isDirty()` 每帧读磁盘解析 YAML

**原因**

两个配置界面的渲染回调每帧调用 `ConfigManager.isDirty()`，而 `isDirty()` 每次都完整重读并解析配置文件：

```java
// common/src/main/java/com/dearxuan/easytweak/client/gui/EasyTweakConfigScreen.java  L78-91
@Override
public void extractRenderState(GuiGraphicsExtractor graphics, int mouseX, int mouseY, float a) {
    super.extractRenderState(graphics, mouseX, mouseY, a);
    ...
    if (ConfigManager.isDirty()) {            // ← 每帧
        ...
    }
}
```

```java
// common/src/main/java/com/dearxuan/easytweak/client/gui/ConfigCategoryScreen.java  L472-477
graphics.centeredText(this.font, this.title, this.width / 2, 12, -1);
if (ConfigManager.isDirty()) {                // ← 每帧
    drawRestartWarning(graphics);
}
```

```java
// common/src/main/java/com/dearxuan/easytweak/config/LaunchConfig.java  L114-117 / L184-209（节选）
public static boolean isDirty() {
    initialize();
    Parsed current = parseFromDisk(false);    // ← Files.readAllLines + 逐行解析
    ...
}
```

**可能的影响**

客户端打开配置界面期间，以帧率（~60 次/秒）对 `config/easytweak.yaml` 做磁盘 IO 与字符串解析。文件小（几十行）不会造成可感知卡顿，但属明显浪费，且在磁盘繁忙/网络盘场景会放大。

**修复方案**

给 `isDirty()` 加缓存：记录上次解析时的 `Files.getLastModifiedTime(CONFIG_FILE)`，mtime 未变化直接返回缓存结果；或界面在 `init()` 时解析一次存字段。推荐 mtime 方案（能感知外部编辑器改动，保持现有"文件被改 → 显示红字"的行为）。

---

### D2. NeoForge 端刷怪笼开关开启时会绕过 `PositionCheck` 事件

**原因**

NeoForge 把原版两个检查合并为一个事件入口：

```java
// neoforge 26.1.2.130 源码: net.neoforged.neoforge.event.EventHooks#checkSpawnPositionSpawner  L278-286
public static boolean checkSpawnPositionSpawner(Mob mob, ServerLevelAccessor level, EntitySpawnReason spawnType,
                                                SpawnData spawnData, BaseSpawner spawner) {
    var event = new PositionCheck(mob, level, spawnType, spawner);
    NeoForge.EVENT_BUS.post(event);
    if (event.getResult() == PositionCheck.Result.DEFAULT) {
        // Spawners do not evaluate Mob#checkSpawnRules if any custom rules are present.
        return (spawnData.getCustomSpawnRules().isPresent() || mob.checkSpawnRules(level, spawnType))
            && mob.checkSpawnObstruction(level);
    }
    return event.getResult() == PositionCheck.Result.SUCCEED;
}
```

mixin 在任一开关开启时复刻判定、不再走 `original.call`：

```java
// common/src/main/java/com/dearxuan/easytweak/mixin/betterSpawner/spawnCheckNeoForge/BaseSpawnerNeoForgeMixin.java  L32-43
private boolean easytweak$spawnChecks(Mob mob, ServerLevelAccessor level, EntitySpawnReason spawnReason,
                                      SpawnData spawnData, BaseSpawner spawner, Operation<Boolean> original) {
    ModConfig.BetterSpawner cfg = ConfigManager.get().BetterSpawner;
    if (!cfg.Disable_Light_Restriction && !cfg.Disable_Fluid_Restriction) {
        return original.call(mob, level, spawnReason, spawnData, spawner);
    }
    boolean rulesOk = cfg.Disable_Light_Restriction
            || spawnData.getCustomSpawnRules().isPresent()
            || mob.checkSpawnRules(level, spawnReason);
    boolean obstructionOk = cfg.Disable_Fluid_Restriction || mob.checkSpawnObstruction(level);
    return rulesOk && obstructionOk;
}
```

**可能的影响**

`Disable_Light_Restriction` 或 `Disable_Fluid_Restriction` 开启时，`PositionCheck` 事件不再被触发——依赖该事件拦截刷怪笼生成的其他模组（如区域保护、怪物禁刷类）会失效。两开关全关时走 `original`，事件正常。复刻判定与 `EventHooks` 逻辑逐项等价，无行为偏差。

**修复方案**

NeoForge 无细粒度 hook，无法既跳过原版检查又触发事件，属平台固有限制。建议：保留现状，在类注释与 FEATURES.md 附注中明确"开启后 NeoForge 的刷怪笼位置检查事件将被绕过"。

---

### D3. 配置主页分类列表无滚动，矮窗口下显示不全

**原因**

```java
// common/src/main/java/com/dearxuan/easytweak/client/gui/EasyTweakConfigScreen.java  L57-75（节选）
int bottomLimit = this.height - 32;

int y = listTop;
for (Field field : categories) {
    if (y + buttonHeight > bottomLimit) {
        break;        // ← 超出可视区直接丢弃剩余分类
    }
    ...
}
```

**可能的影响**

8 个分类按钮从 y=40 开始、每个 22px；当窗口高度不足以容纳时，后面的分类（如 MobActivity/Recipes）不显示且无法访问——用户无法通过主页进入这些分类的配置页。

**修复方案**

为主页加滚动（`ConfigCategoryScreen` 已有完整的滚动实现可复用：`scrollWidgets` + `applyScroll` + 滚轮/拖拽处理）；或改为两列网格布局降低所需高度。

---

### E1. `Spawner_Range` 的"边长"语义与原版字段语义不一致，且奇数整除截断

**原因**

原版 `spawnRange` 默认 4，同时参与出生坐标偏移与附近实体统计半径：

```java
// net.minecraft.world.level.BaseSpawner  L42/L56/L211  (mc 26.1.2 反编译)
private static final int DEFAULT_SPAWN_RANGE = 4;
private int spawnRange = 4;
this.spawnRange = input.getIntOr("SpawnRange", 4);
```

```java
// net.minecraft.world.level.BaseSpawner#serverTick  L110-114 / L141
pos.getX() + (random.nextDouble() - random.nextDouble()) * this.spawnRange + 0.5,   // 偏移上限 ≈ spawnRange + 0.5
pos.getY() + random.nextInt(3) - 1,
...
new AABB(pos.getX(), pos.getY(), pos.getZ(), pos.getX() + 1, pos.getY() + 1, pos.getZ() + 1).inflate(this.spawnRange)
```

而模组把配置值当作"边长"，除以 2 写入字段：

```java
// common/src/main/java/com/dearxuan/easytweak/mixin/betterSpawner/customParams/BaseSpawnerMixin.java  L81-94（节选）
this.requiredPlayerRange = cfg.Player_Range;
...
this.spawnRange = cfg.Spawner_Range / 2;    // ← 边长 → 半径，整除截断
```

配置与文案：

```java
// common/src/main/java/com/dearxuan/easytweak/config/ModConfig.java  L117-119
/** 刷怪方形区域边长, 范围是正方形 */
@EasyConfig(value = @Value(min = 1, max = 32, defined = true), mixinPackage = {"betterSpawner.customParams"})
public int Spawner_Range = 8;
```

```json
// common/src/main/resources/assets/easytweak/lang/zh_cn.json  L57-58
"easytweak.BetterSpawner.Spawner_Range": "刷怪范围",
"easytweak.BetterSpawner.Spawner_Range.tooltip": "生成怪物区域的方形边长",
```

**可能的影响**

- 默认值下自洽（8/2=4 恰与原版 `SpawnRange=4` 等效），但用户把"刷怪范围"从 8 改成 9 时实际半径从 4 变为 4（9/2 整除截断），从 8 改成 7 时半径变 3——**奇数设置不产生预期变化**；
- FEATURES.md 只写"刷怪范围（默认 8 格）"，与配置注释"方形边长"措辞不一致，容易理解为半径。

**修复方案**

任选其一（推荐方案 1，改动最小）：
1. 文档对齐：FEATURES.md 改为"生成区域边长（默认 8，等效原版 SpawnRange 4）"，tooltip 保持"方形边长"；可在 mixin 中改为 `(cfg.Spawner_Range + 1) / 2` 消除奇数截断的方向偏差（或四舍五入）。
2. 语义对齐原版：配置直接对应 `spawnRange` 字段（默认值改 4，FEATURES.md 相应更新为"默认 4 格"），删除 `/2`，完全沿用原版字段语义。

---

### E2. "取消光照限制"实际跳过的是整个放置规则谓词

**原因**

`SpawnPlacements.checkSpawnRules` 执行的是每个实体注册的完整放置谓词（光照只是其中一部分）：

```java
// net.minecraft.world.entity.SpawnPlacements#checkSpawnRules  L74-79  (mc 26.1.2 反编译)
public static <T extends Entity> boolean checkSpawnRules(
        final EntityType<T> type, final ServerLevelAccessor level, final EntitySpawnReason spawnReason,
        final BlockPos pos, final RandomSource random) {
    SpawnPlacements.Data data = (SpawnPlacements.Data)DATA_BY_TYPE.get(type);
    return data == null || data.predicate.test(type, level, spawnReason, pos, random);   // ← 完整谓词
}
```

```java
// common/src/main/java/com/dearxuan/easytweak/mixin/betterSpawner/lightRestriction/BaseSpawnerLightMixin.java  L27-45
@WrapOperation(
        method = "serverTick",
        at = @At(value = "INVOKE",
                 target = "Lnet/minecraft/world/entity/SpawnPlacements;checkSpawnRules(Lnet/minecraft/world/entity/EntityType;Lnet/minecraft/world/level/ServerLevelAccessor;Lnet/minecraft/world/entity/EntitySpawnReason;Lnet/minecraft/core/BlockPos;Lnet/minecraft/util/RandomSource;)Z"))
private boolean easytweak$ignorePlacementRules(...) {
    if (ConfigManager.get().BetterSpawner.Disable_Light_Restriction) {
        return true;      // ← 跳过整个放置谓词，不止光照
    }
    return original.call(type, level, spawnReason, pos, random);
}
```

**可能的影响**

刷怪笼场景下，放置谓词通常以光照/空间规则为主，跳过整个谓词与"不再受光照限制"的用户预期基本重合；个别怪物（如需要特定地面的规则）可能在更宽的位置生成。属于"文案精度"问题，非行为缺陷。

**修复方案**

无需改代码。可在 FEATURES.md 或 tooltip 中表述为"跳过刷怪位置的生成条件检查（光照等）"；类注释已写"跳过刷怪位置放置规则检查（SpawnPlacements）"，保持即可。

---

## 四、核对无误项（摘要）

- **两端差异全部处理正确**：NeoForge patched `BaseSpawner.serverTick` 中 `mob.checkSpawnRules/checkSpawnObstruction` 已移入 `EventHooks.checkSpawnPositionSpawner`（Fabric 端两个对应 WrapOperation 仅注册于 fabric json；NeoForge 端由 `BaseSpawnerNeoForgeMixin` 整体包装，复刻逻辑与 `EventHooks` 逐项等价）；`SpawnPlacements.checkSpawnRules` 调用点两端保留，common 注入两端有效。
- **NeoForge 经验补丁**：`SpawnerBlock` 的 `spawnAfterBreak` 仅剩 `super` 调用、经验移入 `getExpDrop`（修 MC-273642），`SpawnerBlockNeoForgeMixin` 注入 `getExpDrop` 正确；Fabric 端原版 `spawnAfterBreak` 保留 `popExperience`，`@ModifyVariable` 参数序号正确。
- **铁砧**：`Mth.clamp(JJJ)` 与 `calculateIncreasedRepairCost` 调用点在 vanilla `createResult`（L237/L262）与 NeoForge `createResultInternal` 中均存在，双端方法名拆分正确。
- **经验修补**：26.1 `hurtAndBreak` 向 `applyDamage` 传的是"当前损坏+本次增量"（`getDamageValue() + newAmount`），mixin 的 totalDamage 处理与注释一致；NeoForge 的 ServerPlayer 重载仅委托到 LivingEntity 重载，注入 LivingEntity 重载可覆盖全部路径；`giveExperiencePoints` 支持负数（clamp ≥0 + 进度回退循环）。
- **无限**：`Player.getProjectile` 被 `BowItem`（L30/L97）与 `CrossbowItem`（L71/L92）共同调用，弩同样生效；创造模式分支返回非空箭不受影响；`ammo_use` 谓词从 `minecraft:arrow`（单物品）改为 `#minecraft:arrows`（tag）正是"特殊箭矢不消耗"的最小修改。
- **注册表补丁注入点**：`FileToIdConverter.listMatchingResources` 全项目唯一调用点为 `ResourceManagerRegistryLoadTask.load`（返回 Map 直接决定注册表元素），`recipe`/`enchantment` 前缀判定精确，assets 侧加载不受影响。
- **僵尸破门**：`setCanBreakDoors` 的 `WrapOperation` 保留了 `navigation.setCanOpenDoors(true)`（僵尸仍可开门，只是不破门）；`canBreakDoors()` 注入同时影响 `MoveThroughVillageGoal`（方法引用 L121）与 NBT 保存（L392），非冗余。
- **猪灵/传送门/蝙蝠/恶魂**：`randomTick`/`checkBatSpawnRules`/`checkGhastSpawnRules`/`isConverting` 的调用者核查均无计划外副作用（`isConverting` 仅被转化计时与转化音效两处调用）。
- **Creeper 爆炸**：字节码确认 `explodeCreeper` 的 `invokevirtual` owner 为 `net/minecraft/server/level/ServerLevel`（6 参重载），与 mixin target 一致；NeoForge patched `Creeper` 该处未被修改；`ExplosionInteraction.NONE` 不破坏方块但保留实体伤害，符合 FEATURES。
- **事件功能**：玩家头颅在死亡时刻直接取实体位置（NeoForge `LivingDeathEvent` 早于 `lastDeathLocation` 写入，注释正确）；NeoForge 战利品追加采用编解码往返，仅在目标表命中时执行，开销可控。

---

## 五、建议处理顺序

1. **A1 + A2 + C3（一并做）**：附魔补丁改为运行时读取原版 JSON、按开关增删字段；`FEATURES.md` 明确"无限附弩"归属；删除 mending 补丁（C1 顺带完成）。
2. **B1**：耕地 mixin 改为 `WrapOperation` 包 `turnToDirt`，补摔落伤害回归用例。
3. **B2**：实现 ×2 门限或改文档，三者（文档/tooltip/实测）对齐。
4. **D1**：`isDirty()` 加 mtime 缓存。
5. **C2 / C4a / C4b / C4d / C5**：纯删减，风险低，可一批做完后跑 `auto_test` 双端回归。
6. **C4c / C4e / D2 / D3 / E1 / E2**：低优先级，按需处理。

> 每一步改完建议运行 `python run_all.py`（在 `auto_test/` 内）做双端注入集回归；C3 的运行时补丁改动会改变注入行为路径，重点跑 Enchantment 相关用例与 OFF 负控。
