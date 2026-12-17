package com.dearxuan.easytweak.mixin.betterSpawner.spawnCheckNeoForge;

import com.dearxuan.easytweak.config.ConfigManager;
import com.dearxuan.easytweak.config.ModConfig;
import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.level.BaseSpawner;
import net.minecraft.world.level.ServerLevelAccessor;
import net.minecraft.world.level.SpawnData;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;

/**
 * NeoForge 端: 刷怪笼光照 / 流体限制解除.
 * NeoForge 将 serverTick 内的 mob.checkSpawnRules 与 mob.checkSpawnObstruction
 * 替换为 EventHooks.checkSpawnPositionSpawner, 原版调用点不存在,
 * 因此在 EventHooks 调用点整体包装: 按开关跳过对应检查并复刻其余原版判定,
 * 两项均关闭时保持 NeoForge 原行为.
 *
 * <p>平台固有限制: 任一开关开启时不再走 EventHooks, NeoForge 的 PositionCheck
 * 事件不会被触发, 依赖该事件拦截刷怪笼生成的其他模组将失效 (见 FEATURES.md 附注).</p>
 */
@Mixin(BaseSpawner.class)
public class BaseSpawnerNeoForgeMixin {

    @WrapOperation(
            method = "serverTick",
            at = @At(
                    value = "INVOKE",
                    target = "Lnet/neoforged/neoforge/event/EventHooks;checkSpawnPositionSpawner(Lnet/minecraft/world/entity/Mob;Lnet/minecraft/world/level/ServerLevelAccessor;Lnet/minecraft/world/entity/EntitySpawnReason;Lnet/minecraft/world/level/SpawnData;Lnet/minecraft/world/level/BaseSpawner;)Z"
            )
    )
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
}
