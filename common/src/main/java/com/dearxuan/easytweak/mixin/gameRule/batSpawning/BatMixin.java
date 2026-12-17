package com.dearxuan.easytweak.mixin.gameRule.batSpawning;

import com.dearxuan.easytweak.config.ConfigManager;
import net.minecraft.world.entity.ambient.Bat;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * 禁止蝙蝠自然生成.
 */
@Mixin(Bat.class)
public class BatMixin {

    @Inject(method = "checkBatSpawnRules", at = @At("HEAD"), cancellable = true)
    private static void easytweak$noBatSpawn(CallbackInfoReturnable<Boolean> cir) {
        if (ConfigManager.get().GameRule.Disable_Bat_Spawning) {
            cir.setReturnValue(false);
        }
    }
}
