package com.dearxuan.easytweak.util;

import com.dearxuan.easytweak.config.ConfigManager;
import net.minecraft.core.HolderLookup;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.storage.loot.LootPool;
import net.minecraft.world.level.storage.loot.entries.LootItem;
import net.minecraft.world.level.storage.loot.functions.EnchantedCountIncreaseFunction;
import net.minecraft.world.level.storage.loot.functions.SetItemCountFunction;
import net.minecraft.world.level.storage.loot.predicates.LootItemRandomChanceWithEnchantedBonusCondition;
import net.minecraft.world.level.storage.loot.providers.number.ConstantValue;
import net.minecraft.world.level.storage.loot.providers.number.UniformGenerator;

/**
 * 战利品池构建工具, 供 Fabric/NeoForge 两端的事件处理器共用.
 */
public class LootPoolHelper {

    public static LootPool.Builder singleItemPool(net.minecraft.world.item.Item item) {
        return LootPool.lootPool()
                .setRolls(ConstantValue.exactly(1.0F))
                .add(LootItem.lootTableItem(item));
    }

    public static LootPool.Builder spawnerPool() {
        return singleItemPool(Items.SPAWNER);
    }

    public static LootPool.Builder buddingAmethystPool() {
        return singleItemPool(Items.BUDDING_AMETHYST);
    }

    /**
     * 烈焰棒池: 数量 0~1, 受抢夺加成, 不要求玩家击杀.
     */
    public static LootPool.Builder blazeRodPool(HolderLookup.Provider registries) {
        return LootPool.lootPool()
                .setRolls(ConstantValue.exactly(1.0F))
                .add(LootItem.lootTableItem(Items.BLAZE_ROD))
                .apply(SetItemCountFunction.setCount(UniformGenerator.between(0.0F, 1.0F)))
                .apply(EnchantedCountIncreaseFunction.lootingMultiplier(registries, UniformGenerator.between(0.0F, 1.0F)));
    }

    /**
     * 凋灵骷髅战利品池: 煤炭、骨头与头颅, 不要求玩家击杀.
     */
    public static LootPool.Builder witherSkeletonPool(HolderLookup.Provider registries, WitherPart part) {
        return switch (part) {
            case COAL -> LootPool.lootPool()
                    .setRolls(ConstantValue.exactly(1.0F))
                    .add(LootItem.lootTableItem(Items.COAL))
                    .apply(SetItemCountFunction.setCount(UniformGenerator.between(-1.0F, 1.0F)))
                    .apply(EnchantedCountIncreaseFunction.lootingMultiplier(registries, UniformGenerator.between(0.0F, 1.0F)));
            case BONE -> LootPool.lootPool()
                    .setRolls(ConstantValue.exactly(1.0F))
                    .add(LootItem.lootTableItem(Items.BONE))
                    .apply(SetItemCountFunction.setCount(UniformGenerator.between(0.0F, 2.0F)))
                    .apply(EnchantedCountIncreaseFunction.lootingMultiplier(registries, UniformGenerator.between(0.0F, 1.0F)));
            case SKULL -> LootPool.lootPool()
                    .setRolls(ConstantValue.exactly(1.0F))
                    .add(LootItem.lootTableItem(Items.WITHER_SKELETON_SKULL))
                    .when(LootItemRandomChanceWithEnchantedBonusCondition.randomChanceAndLootingBoost(registries, 0.025F, 0.01F));
        };
    }

    public enum WitherPart {
        COAL,
        BONE,
        SKULL
    }

    /**
     * 当前是否需要为某张战利品表追加池 (含刷怪笼可挖掘).
     */
    public static boolean spawnerLootEnabled() {
        return ConfigManager.get().BetterSpawner.Drop_Spawner_Itself;
    }

    public static boolean blazeRodEnabled() {
        return ConfigManager.get().LootTable.Always_Drop_Blaze_Rod;
    }

    public static boolean witherSkeletonEnabled() {
        return ConfigManager.get().LootTable.Wither_Skeleton_Drop_Skull;
    }

    public static boolean buddingAmethystEnabled() {
        return ConfigManager.get().LootTable.Mineable_Budding_Amethyst;
    }

    private LootPoolHelper() {
    }
}
