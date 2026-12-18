package com.dearxuan.easytweak.config;

import com.dearxuan.easytweak.config.retention.EasyConfig;
import com.dearxuan.easytweak.config.retention.Value;

public class ModConfig {

    public MobGriefing MobGriefing = new MobGriefing();

    public GameRule GameRule = new GameRule();

    public BetterSpawner BetterSpawner = new BetterSpawner();

    public Enchantment Enchantment = new Enchantment();

    public StackableItem StackableItem = new StackableItem();

    public LootTable LootTable = new LootTable();

    public MobActivity MobActivity = new MobActivity();

    public Recipes Recipes = new Recipes();

    /**
     * 生物破坏类
     */
    public static class MobGriefing {

        /** 禁止末影人搬动物品 */
        @EasyConfig(mixinPackage = {"mobGriefing.endermanPickUp"})
        public boolean Disable_Enderman_Pick_Up = false;

        /** 禁止苦力怕破坏方块 */
        @EasyConfig(mixinPackage = {"mobGriefing.creeperGriefing"})
        public boolean Disable_Creeper_Griefing = false;

        /** 禁止恶魂破坏方块 */
        @EasyConfig(mixinPackage = {"mobGriefing.ghastGriefing"})
        public boolean Disable_Ghast_Griefing = false;

        /** 禁用僵尸破门 */
        @EasyConfig(mixinPackage = {"mobGriefing.zombieBreakDoor"})
        public boolean Disable_Zombie_Break_Door = false;
    }

    /**
     * 游戏规则类
     */
    public static class GameRule {

        /** 禁止地狱门生成僵尸猪人 */
        @EasyConfig(mixinPackage = {"gameRule.portalPiglin"})
        public boolean Disable_Nether_Portal_Spawning_Zombified_Piglin = false;

        /** 禁止生成蝙蝠 */
        @EasyConfig(mixinPackage = {"gameRule.batSpawning"})
        public boolean Disable_Bat_Spawning = false;

        /** 禁止在地狱的基岩上层生成恶魂 */
        @EasyConfig(mixinPackage = {"gameRule.ghastAboveBedrock"})
        public boolean Disable_Ghast_Spawning_Above_Bedrock = false;

        /** 不再踩踏耕地 */
        @EasyConfig(mixinPackage = {"gameRule.trample"})
        public boolean Disable_Trample = false;

        /** 玩家被另一名玩家击杀时, 掉落头颅 (事件实现, 无 mixin) */
        @EasyConfig
        public boolean Drop_Player_Head = false;

        /** 加快紫水晶母岩的生成速度 */
        @EasyConfig(mixinPackage = {"gameRule.fastAmethyst"})
        public boolean Fast_Budding_Amethyst = false;

        /** 快速治愈僵尸村民: 喂食金苹果后 4~10 秒完成转化 (原为约 2~5 分钟) */
        @EasyConfig(mixinPackage = {"gameRule.superbMedical"})
        public boolean Fast_Zombie_Villager_Cure = false;
    }

    /**
     * 刷怪笼强化类. 强化包已拆为独立开关, 各自控制自己的 mixin 或事件.
     */
    public static class BetterSpawner {

        /** 刷怪笼被挖掘时掉落刷怪笼方块自身 (战利品事件实现, 无 mixin) */
        @EasyConfig
        public boolean Drop_Spawner_Itself = false;

        /** 挖掘刷怪笼不再掉落经验 */
        @EasyConfig(mixinPackage = {"betterSpawner.noExperience"})
        public boolean No_Experience = false;

        /** 怪物被玩家击杀时有概率掉落对应刷怪蛋 (事件实现, 无 mixin) */
        @EasyConfig
        public boolean Mob_Drop_Spawn_Egg = false;

        /** 对刷怪笼使用刷怪蛋改写类型时掉出原本的刷怪蛋 */
        @EasyConfig(mixinPackage = {"betterSpawner.eggSwap"})
        public boolean Egg_Swap_Drop_Original = false;

        /** 刷怪笼激活距离 */
        @EasyConfig(value = @Value(min = 1, max = 128, defined = true), mixinPackage = {"betterSpawner.customParams"})
        public int Player_Range = 16;

        /** 刷怪笼附近允许的最大同种怪物数量 */
        @EasyConfig(value = @Value(min = 1, max = 1024, defined = true), mixinPackage = {"betterSpawner.customParams"})
        public int Max_Nearby_Mobs = 6;

        /** 下次刷怪的最小等待时间 */
        @EasyConfig(value = @Value(min = 1, max = 1200, defined = true), mixinPackage = {"betterSpawner.customParams"})
        public int Min_Delay = 200;

        /** 下次刷怪的最大等待时间 */
        @EasyConfig(value = @Value(min = 1, max = 1200, defined = true), mixinPackage = {"betterSpawner.customParams"})
        public int Max_Delay = 800;

        /** 刷怪方形区域边长, 范围是正方形 */
        @EasyConfig(value = @Value(min = 1, max = 32, defined = true), mixinPackage = {"betterSpawner.customParams"})
        public int Spawner_Range = 8;

        /** 刷怪高度 */
        @EasyConfig(value = @Value(min = 1, max = 16, defined = true), mixinPackage = {"betterSpawner.customParams"})
        public int Spawner_Height = 3;

        /** 每次生成的怪物数量 */
        @EasyConfig(value = @Value(min = 1, max = 16, defined = true), mixinPackage = {"betterSpawner.customParams"})
        public int Spawner_Count = 4;

        /** 取消光照限制 */
        @EasyConfig(mixinPackage = {"betterSpawner.lightRestriction", "betterSpawner.spawnCheckNeoForge"})
        public boolean Disable_Light_Restriction = false;

        /** 取消流体限制 */
        @EasyConfig(mixinPackage = {"betterSpawner.fluidRestriction", "betterSpawner.spawnCheckNeoForge"})
        public boolean Disable_Fluid_Restriction = false;
    }

    /**
     * 附魔类
     */
    public static class Enchantment {

        /** 禁用附魔冲突检测 (附魔补丁实现) */
        @EasyConfig(mixinPackage = {"registry.patches"})
        public boolean Disable_Enchantments_Conflict = false;

        /** 附魔无限的弓(或弩)不再需要背包拥有箭, 同时特殊箭矢不会减少 */
        @EasyConfig(mixinPackage = {"enchantment.realInfinity", "registry.patches"})
        public boolean Real_Infinity = false;

        /** 弓的附魔对弩生效 (附魔补丁实现) */
        @EasyConfig(mixinPackage = {"registry.patches"})
        public boolean Better_Crossbow = false;

        /** 不再出现过于昂贵提示, 附魔最大经验值为39 */
        @EasyConfig(mixinPackage = {"enchantment.neverExpensive"})
        public boolean Never_Expensive = false;

        /** 经验修补直接使用玩家经验对工具修复 */
        @EasyConfig(mixinPackage = {"enchantment.betterMending"})
        public boolean Better_Mending = false;
    }

    /**
     * 可堆叠物品类
     */
    public static class StackableItem {

        /** 药水可堆叠 */
        @EasyConfig(value = @Value(min = 1, max = 64, defined = true), mixinPackage = {"stackableItem.potions"})
        public int Potions = 1;

        /** 雪球可堆叠 */
        @EasyConfig(value = @Value(min = 1, max = 64, defined = true), mixinPackage = {"stackableItem.snowball"})
        public int Snowball = 16;

        /** 床可堆叠 */
        @EasyConfig(value = @Value(min = 1, max = 64, defined = true), mixinPackage = {"stackableItem.bed"})
        public int Bed = 1;
    }

    /**
     * 战利品类 (事件实现, 无 mixin)
     */
    public static class LootTable {

        /** 烈焰人死亡时不再要求玩家击杀, 按概率掉落烈焰棒 (受抢夺加成) */
        @EasyConfig
        public boolean Blaze_Drop_Rod = false;

        /** 凋零骷髅死亡时不再要求玩家击杀, 可掉落煤炭、骨头与头颅 */
        @EasyConfig
        public boolean Wither_Skeleton_Drops = false;

        /** 紫水晶母岩被挖掘时掉落自身 */
        @EasyConfig
        public boolean Drop_Budding_Amethyst_Itself = false;
    }

    /**
     * 生物行为类
     */
    public static class MobActivity {

        /** 禁止猪灵在主世界变为僵尸猪人 */
        @EasyConfig(mixinPackage = {"mobActivity.piglinZombify"})
        public boolean Disable_Piglin_Zombify = false;

        /** 苦力怕主动攻击雪傀儡 */
        @EasyConfig(mixinPackage = {"mobActivity.creeperSnowGolem"})
        public boolean Creeper_Attack_Snow_Golem = false;
    }

    /**
     * 配方类 (数据包补丁实现, 共用 registry.patches 注入点)
     */
    public static class Recipes {

        /** 启用附魔金苹果合成配方 */
        @EasyConfig(mixinPackage = {"registry.patches"})
        public boolean Enchanted_Golden_Apple = false;

        /** 启用紫水晶母岩合成配方 */
        @EasyConfig(mixinPackage = {"registry.patches"})
        public boolean Budding_Amethyst = false;
    }
}
