package com.dearxuan.easytweak;

import com.dearxuan.easytweak.config.ConfigManager;
import com.dearxuan.easytweak.util.DeathDrops;
import com.dearxuan.easytweak.util.LootPoolHelper;
import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.mojang.serialization.JsonOps;
import net.minecraft.core.HolderLookup;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.storage.loot.LootPool;
import net.minecraft.world.level.storage.loot.LootTable;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.LootTableLoadEvent;
import net.neoforged.neoforge.event.entity.living.LivingDeathEvent;

import java.util.ArrayList;
import java.util.List;
import java.util.Objects;

/**
 * NeoForge 端事件注册: 战利品表与死亡掉落均使用 NeoForge 事件, 不依赖 Mixin.
 */
@EventBusSubscriber(modid = Constants.MOD_ID)
public class NeoForgeEventHandler {

    /**
     * 战利品表加载: 追加自定义战利品池.
     */
    @SubscribeEvent
    public static void onLootTableLoad(LootTableLoadEvent event) {
        Identifier name = event.getName();
        HolderLookup.Provider registries = event.getRegistries();
        List<LootPool.Builder> pools = new ArrayList<>();

        if (LootPoolHelper.spawnerLootEnabled() && Objects.equals(name, blockLoot(Blocks.SPAWNER))) {
            pools.add(LootPoolHelper.spawnerPool());
        }
        if (LootPoolHelper.buddingAmethystEnabled() && Objects.equals(name, blockLoot(Blocks.BUDDING_AMETHYST))) {
            pools.add(LootPoolHelper.buddingAmethystPool());
        }
        if (LootPoolHelper.blazeRodEnabled() && Objects.equals(name, entityLoot(EntityType.BLAZE))) {
            pools.add(LootPoolHelper.blazeRodPool(registries));
        }
        if (LootPoolHelper.witherSkeletonEnabled() && Objects.equals(name, entityLoot(EntityType.WITHER_SKELETON))) {
            pools.add(LootPoolHelper.witherSkeletonPool(registries, LootPoolHelper.WitherPart.COAL));
            pools.add(LootPoolHelper.witherSkeletonPool(registries, LootPoolHelper.WitherPart.BONE));
            pools.add(LootPoolHelper.witherSkeletonPool(registries, LootPoolHelper.WitherPart.SKULL));
        }

        if (!pools.isEmpty()) {
            event.setTable(addPools(event.getTable(), registries, pools));
        }
    }

    /**
     * 死亡掉落: 玩家头颅与刷怪蛋.
     */
    @SubscribeEvent
    public static void onLivingDeath(LivingDeathEvent event) {
        LivingEntity entity = event.getEntity();
        if (entity instanceof Player player) {
            DeathDrops.onPlayerDeath(player, event.getSource());
        } else if (entity instanceof Mob mob) {
            DeathDrops.onMobDeath(mob, event.getSource());
        }
    }

    private static Identifier blockLoot(Block block) {
        return block.getLootTable().map(ResourceKey::identifier).orElse(null);
    }

    private static Identifier entityLoot(EntityType<?> type) {
        return type.getDefaultLootTable().map(ResourceKey::identifier).orElse(null);
    }

    /**
     * NeoForge 战利品表事件只提供已构建的 LootTable, 通过编解码往返在原表基础上追加战利品池.
     */
    private static LootTable addPools(LootTable table, HolderLookup.Provider registries, List<LootPool.Builder> pools) {
        var ops = registries.createSerializationContext(JsonOps.INSTANCE);
        JsonElement json = LootTable.DIRECT_CODEC.encodeStart(ops, table).getOrThrow();
        JsonObject object = json.getAsJsonObject();
        JsonArray poolArray = object.has("pools") ? object.getAsJsonArray("pools") : new JsonArray();
        for (LootPool.Builder pool : pools) {
            poolArray.add(LootPool.CODEC.encodeStart(ops, pool.build()).getOrThrow());
        }
        object.add("pools", poolArray);
        return LootTable.DIRECT_CODEC.parse(ops, object).getOrThrow();
    }
}
