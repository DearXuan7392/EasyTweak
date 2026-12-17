package com.dearxuan.easytweak.mixin.gameRule.trample;

import com.dearxuan.easytweak.config.ConfigManager;
import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import net.minecraft.core.BlockPos;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.FarmlandBlock;
import net.minecraft.world.level.block.state.BlockState;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;

/**
 * 实体落在耕地上不再将其踩踏为泥土: 仅拦截 turnToDirt 调用,
 * 保留 super.fallOn 的摔落伤害与其余原版逻辑.
 */
@Mixin(FarmlandBlock.class)
public class FarmlandMixin {

    @WrapOperation(
            method = "fallOn",
            at = @At(
                    value = "INVOKE",
                    target = "Lnet/minecraft/world/level/block/FarmlandBlock;turnToDirt(Lnet/minecraft/world/entity/Entity;Lnet/minecraft/world/level/block/state/BlockState;Lnet/minecraft/world/level/Level;Lnet/minecraft/core/BlockPos;)V"
            )
    )
    private void easytweak$noTrample(Entity entity, BlockState state, Level level, BlockPos pos, Operation<Void> original) {
        if (!ConfigManager.get().GameRule.Disable_Trample) {
            original.call(entity, state, level, pos);
        }
    }
}