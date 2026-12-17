package com.dearxuan.easytweak.mixin.betterSpawner.fluidRestriction;

import com.dearxuan.easytweak.config.ConfigManager;
import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.level.BaseSpawner;
import net.minecraft.world.level.LevelReader;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;

/**
 * 取消刷怪笼的流体限制: 刷怪笼可以在液体中生成怪物, 仍保留方块碰撞检查.
 */
@Mixin(BaseSpawner.class)
public class BaseSpawnerFluidMixin {

    @WrapOperation(
            method = "serverTick",
            at = @At(
                    value = "INVOKE",
                    target = "Lnet/minecraft/world/entity/Mob;checkSpawnObstruction(Lnet/minecraft/world/level/LevelReader;)Z"
            )
    )
    private boolean easytweak$ignoreFluid(Mob instance, LevelReader level, Operation<Boolean> original) {
        if (ConfigManager.get().BetterSpawner.Disable_Fluid_Restriction) {
            return level.isUnobstructed(instance);
        }
        return original.call(instance, level);
    }
}
