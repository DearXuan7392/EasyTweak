package com.dearxuan.easytweak.mixin.betterSpawner.noExperience;

import com.dearxuan.easytweak.config.ConfigManager;
import net.minecraft.world.level.block.SpawnerBlock;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * NeoForge 端: 挖掘刷怪笼不再掉落经验.
 * NeoForge 将刷怪笼经验掉落移至 getExpDrop (spawnAfterBreak 不再弹出经验),
 * 修改 spawnAfterBreak 的 dropExperience 参数在 NeoForge 上无效果.
 */
@Mixin(SpawnerBlock.class)
public abstract class SpawnerBlockNeoForgeMixin {

    @Inject(method = "getExpDrop", at = @At("HEAD"), cancellable = true)
    private void easytweak$noExperience(CallbackInfoReturnable<Integer> cir) {
        if (ConfigManager.get().BetterSpawner.No_Experience) {
            cir.setReturnValue(0);
        }
    }
}
