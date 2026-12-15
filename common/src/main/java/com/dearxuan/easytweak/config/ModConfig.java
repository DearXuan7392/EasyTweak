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

        /**
         * 禁止末影人搬动物品
         */
        @EasyConfig
        public boolean Disable_Enderman_Pick_Up = false;

        /**
         * 禁止苦力怕破坏方块
         */
        @EasyConfig
        public boolean Disable_Creeper_Griefing = false;

        /**
         * 禁止恶魂破坏方块
         */
        @EasyConfig
        public boolean Disable_Ghast_Griefing = false;

        /**
         * 禁用僵尸破门
         */
        @EasyConfig
        public boolean Disable_Zombie_Break_Door = false;
    }

    /**
     * 游戏规则类
     */
    public static class GameRule {

        /**
         * 禁止地狱门生成僵尸猪人
         */
        @EasyConfig
        public boolean Disable_Nether_Portal_Spawning_Zombified_Piglin = false;

        /**
         * 禁止生成蝙蝠
         */
        @EasyConfig
        public boolean Disable_Bat_Spawning = false;

        /**
         * 禁止在地狱的基岩上层生成恶魂
         */
        @EasyConfig
        public boolean Disable_Ghast_Spawning_Above_Bedrock = false;

        /**
         * 不再踩踏耕地
         */
        @EasyConfig
        public boolean Disable_Trample = false;

        /**
         * 玩家被另一名玩家击杀时, 掉落头颅
         */
        @EasyConfig
        public boolean Drop_Player_Head = false;

        /**
         * 加快紫水晶母岩的生成速度
         */
        @EasyConfig
        public boolean Fast_Budding_Amethyst = false;

        /**
         * 医术高超, 仅需 4~10 秒便可救回村民
         */
        @EasyConfig
        public boolean Superb_Medical_Skill = false;
    }

    /**
     * 刷怪笼强化类
     */
    public static class BetterSpawner {

        /**
         * 刷怪笼强化
         */
        @EasyConfig
        public boolean Enable = false;

        /**
         * 刷怪笼激活距离
         */
        @EasyConfig(value = @Value(min = 1, max = 128, defined = true))
        public int Player_Range = 16;

        /**
         * 刷怪笼附近最大实体数量
         */
        @EasyConfig(value = @Value(min = 1, max = 1024, defined = true))
        public int Max_Nearby = 6;

        /**
         * 下次刷怪的最小等待时间
         */
        @EasyConfig(value = @Value(min = 1, max = 1200, defined = true))
        public int Min_Delay = 200;

        /**
         * 下次刷怪的最大等待时间
         */
        @EasyConfig(value = @Value(min = 1, max = 1200, defined = true))
        public int Max_Delay = 800;

        /**
         * 刷怪方形区域边长, 范围是正方形
         */
        @EasyConfig(value = @Value(min = 1, max = 32, defined = true))
        public int Spawner_Range = 8;

        /**
         * 刷怪高度
         */
        @EasyConfig(value = @Value(min = 1, max = 16, defined = true))
        public int Spawner_Height = 3;

        /**
         * 每次生成的怪物数量
         */
        @EasyConfig(value = @Value(min = 1, max = 16, defined = true))
        public int Spawner_Count = 4;

        /**
         * 取消光照限制
         */
        @EasyConfig
        public boolean Disable_Light_Restriction = false;

        /**
         * 取消流体限制
         */
        @EasyConfig
        public boolean Disable_Fluid_Restriction = false;
    }

    /**
     * 附魔类
     */
    public static class Enchantment {

        /**
         * 禁用附魔冲突检测
         */
        @EasyConfig
        public boolean Disable_Enchantments_Conflict = false;

        /**
         * 附魔无限的弓(或弩)不再需要背包拥有箭, 同时特殊箭矢不会减少
         */
        @EasyConfig
        public boolean Real_Infinity = false;

        /**
         * 弓的附魔对弩生效
         */
        @EasyConfig
        public boolean Better_Crossbow = false;

        /**
         * 不再出现过于昂贵提示, 附魔最大经验值为39
         */
        @EasyConfig
        public boolean Never_Expensive = false;

        /**
         * 经验修补直接使用玩家经验对工具修复
         */
        @EasyConfig
        public boolean Better_Mending = false;
    }

    /**
     * 可堆叠物品类
     */
    public static class StackableItem {

        /**
         * 药水可堆叠
         */
        @EasyConfig(value = @Value(min = 1, max = 64, defined = true))
        public int Potions = 1;

        /**
         * 雪球可堆叠
         */
        @EasyConfig(value = @Value(min = 1, max = 64, defined = true))
        public int Snowball = 16;

        /**
         * 床可堆叠
         */
        @EasyConfig(value = @Value(min = 1, max = 64, defined = true))
        public int Bed = 1;
    }

    /**
     * 战利品类
     */
    public static class LootTable {

        /**
         * 烈焰人在受到任何来源伤害死亡时总会掉落烈焰棒
         */
        @EasyConfig
        public boolean Always_Drop_Blaze_Rod = false;

        /**
         * 凋零骷髅死亡时总会掉落凋零骷髅头
         */
        @EasyConfig
        public boolean Wither_Skeleton_Drop_Skull = false;

        /**
         * 紫水晶母岩是否可掉落
         */
        @EasyConfig
        public boolean Mineable_Budding_Amethyst = false;
    }

    /**
     * 生物行为类
     */
    public static class MobActivity {

        /**
         * 禁止猪灵在主世界变为僵尸猪人
         */
        @EasyConfig
        public boolean Disable_Piglin_Zombify = false;

        /**
         * 苦力怕主动攻击雪傀儡
         */
        @EasyConfig
        public boolean Creeper_Attack_Snow_Golem = false;
    }

    /**
     * 配方类
     */
    public static class Recipes {

        /**
         * 启用附魔金苹果合成配方
         */
        @EasyConfig
        public boolean Enchanted_Golden_Apple = false;

        /**
         * 启用紫水晶母岩合成配方
         */
        @EasyConfig
        public boolean Budding_Amethyst = false;
    }
}
