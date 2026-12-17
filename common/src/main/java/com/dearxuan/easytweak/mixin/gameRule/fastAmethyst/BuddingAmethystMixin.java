package com.dearxuan.easytweak.mixin.gameRule.fastAmethyst;

import com.dearxuan.easytweak.config.ConfigManager;
import com.llamalad7.mixinextras.injector.ModifyExpressionValue;
import net.minecraft.world.level.block.BuddingAmethystBlock;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;

/**
 * 紫水晶母岩生长速度加倍: 将原版 1/5 的随机门限放宽为 2/5,
 * 生长逻辑完全保留原版实现.
 */
@Mixin(BuddingAmethystBlock.class)
public class BuddingAmethystMixin {

    /** ordinal = 0 仅命中门限处的 nextInt(5), 不影响后续选择生长方向的 nextInt. */
    @ModifyExpressionValue(
            method = "randomTick",
            at = @At(
                    value = "INVOKE",
                    target = "Lnet/minecraft/util/RandomSource;nextInt(I)I",
                    ordinal = 0
            )
    )
    private int easytweak$doubledGate(int original) {
        if (ConfigManager.get().GameRule.Fast_Budding_Amethyst && original <= 1) {
            return 0;
        }
        return original;
    }
}