package com.dearxuan.easytweak.mixin.betterSpawner.lightRestriction;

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
 * 刷怪笼光照限制解除: 跳过刷怪位置放置规则检查 (SpawnPlacements).
 * 实体自身生成规则 (mob.checkSpawnRules) 的注入点在两端不同:
 * Fabric 见 BaseSpawnerVanillaSpawnChecksMixin, NeoForge 见 BaseSpawnerNeoForgeMixin.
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
}
