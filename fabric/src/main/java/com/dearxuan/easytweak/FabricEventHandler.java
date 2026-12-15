package com.dearxuan.easytweak;

import com.dearxuan.easytweak.config.ConfigManager;
import com.dearxuan.easytweak.util.DeathDrops;
import com.dearxuan.easytweak.util.LootPoolHelper;
import net.fabricmc.fabric.api.entity.event.v1.ServerLivingEntityEvents;
import net.fabricmc.fabric.api.loot.v3.LootTableEvents;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.storage.loot.LootTable;

/**
 * Fabric 端事件注册: 战利品表与死亡掉落均使用 Fabric API 事件, 不依赖 Mixin.
 */
public class FabricEventHandler {

    public static void register() {
        // 提前加载配置, 确保事件处理器读到配置
        ConfigManager.get();

        registerLootEvents();
        registerDeathEvents();
    }

    private static void registerLootEvents() {
        ResourceKey<LootTable> spawner = Blocks.SPAWNER.getLootTable().orElse(null);
        ResourceKey<LootTable> buddingAmethyst = Blocks.BUDDING_AMETHYST.getLootTable().orElse(null);
        ResourceKey<LootTable> blaze = EntityType.BLAZE.getDefaultLootTable().orElse(null);
        ResourceKey<LootTable> witherSkeleton = EntityType.WITHER_SKELETON.getDefaultLootTable().orElse(null);

        LootTableEvents.MODIFY.register((key, tableBuilder, source, registries) -> {
            if (spawner != null && spawner.equals(key) && LootPoolHelper.spawnerLootEnabled()) {
                tableBuilder.withPool(LootPoolHelper.spawnerPool());
            }
            if (buddingAmethyst != null && buddingAmethyst.equals(key) && LootPoolHelper.buddingAmethystEnabled()) {
                tableBuilder.withPool(LootPoolHelper.buddingAmethystPool());
            }
            if (blaze != null && blaze.equals(key) && LootPoolHelper.blazeRodEnabled()) {
                tableBuilder.withPool(LootPoolHelper.blazeRodPool(registries));
            }
            if (witherSkeleton != null && witherSkeleton.equals(key) && LootPoolHelper.witherSkeletonEnabled()) {
                tableBuilder.withPool(LootPoolHelper.witherSkeletonPool(registries, LootPoolHelper.WitherPart.COAL));
                tableBuilder.withPool(LootPoolHelper.witherSkeletonPool(registries, LootPoolHelper.WitherPart.BONE));
                tableBuilder.withPool(LootPoolHelper.witherSkeletonPool(registries, LootPoolHelper.WitherPart.SKULL));
            }
        });
    }

    private static void registerDeathEvents() {
        ServerLivingEntityEvents.AFTER_DEATH.register((entity, damageSource) -> {
            if (entity instanceof Player player) {
                DeathDrops.onPlayerDeath(player, damageSource);
            } else if (entity instanceof Mob mob) {
                DeathDrops.onMobDeath(mob, damageSource);
            }
        });
    }
}
