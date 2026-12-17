package com.dearxuan.easytweak.mixin.betterSpawner.lightRestriction;

import com.dearxuan.easytweak.config.ConfigManager;
import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.level.BaseSpawner;
import net.minecraft.world.level.LevelAccessor;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;

/**
 * Fabric 端: 刷怪笼光照限制解除 (实体自身生成规则部分).
 * 原版 serverTick 在 SpawnPlacements 检查外还会调用 mob.checkSpawnRules;
 * NeoForge 已把该调用移入 EventHooks.checkSpawnPositionSpawner (见 BaseSpawnerNeoForgeMixin),
 * 本 Mixin 仅注册于 Fabric.
 */
@Mixin(BaseSpawner.class)
public class BaseSpawnerVanillaSpawnChecksMixin {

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
