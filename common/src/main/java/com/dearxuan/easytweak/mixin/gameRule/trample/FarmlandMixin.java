package com.dearxuan.easytweak.mixin.gameRule.trample;

import com.dearxuan.easytweak.config.ConfigManager;
import net.minecraft.core.BlockPos;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.FarmlandBlock;
import net.minecraft.world.level.block.state.BlockState;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * 实体落在耕地上不再将其踩踏为泥土.
 */
@Mixin(FarmlandBlock.class)
public class FarmlandMixin {

    @Inject(method = "fallOn", at = @At("HEAD"), cancellable = true)
    private void easytweak$noTrample(Level level, BlockState state, BlockPos pos, Entity entity, double fallDistance, CallbackInfo ci) {
        if (ConfigManager.get().GameRule.Disable_Trample) {
            ci.cancel();
        }
    }
}
