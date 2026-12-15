package com.dearxuan.easytweak.mixin.betterSpawner;

import com.dearxuan.easytweak.config.ConfigManager;
import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.SpawnPlacements;
import net.minecraft.world.level.BaseSpawner;
import net.minecraft.world.level.LevelAccessor;
import net.minecraft.world.level.ServerLevelAccessor;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;

/**
 * 取消刷怪笼的光照限制: 刷怪笼生成怪物时跳过放置规则与生物自身的生成规则检查.
 */
@Mixin(BaseSpawner.class)
public class BaseSpawnerLightMixin {

    @WrapOperation(
            method = "serverTick",
            at = @At(
                    value = "INVOKE",
                    target = "Lnet/minecraft/world/entity/SpawnPlacements;checkSpawnRules(Lnet/minecraft/world/entity/EntityType;Lnet/minecraft/world/level/ServerLevelAccessor;Lnet/minecraft/world/entity/EntitySpawnReason;Lnet/minecraft/core/BlockPos;Lnet/minecraft/util/RandomSource;)Z"
            )
    )
    private boolean easytweak$ignorePlacementRules(
            EntityType<?> type,
            ServerLevelAccessor level,
            EntitySpawnReason spawnReason,
            BlockPos pos,
            RandomSource random,
            Operation<Boolean> original) {
        if (ConfigManager.get().BetterSpawner.Disable_Light_Restriction) {
            return true;
        }
        return original.call(type, level, spawnReason, pos, random);
    }

    @WrapOperation(
            method = "serverTick",
            at = @At(
                    value = "INVOKE",
                    target = "Lnet/minecraft/world/entity/Mob;checkSpawnRules(Lnet/minecraft/world/level/LevelAccessor;Lnet/minecraft/world/entity/EntitySpawnReason;)Z"
            )
    )
    private boolean easytweak$ignoreMobSpawnRules(Mob instance, LevelAccessor level, EntitySpawnReason spawnReason, Operation<Boolean> original) {
        if (ConfigManager.get().BetterSpawner.Disable_Light_Restriction) {
            return true;
        }
        return original.call(instance, level, spawnReason);
    }
}
