package com.dearxuan.easytweak.mixin.mobActivity.piglinZombify;

import com.dearxuan.easytweak.config.ConfigManager;
import net.minecraft.world.entity.monster.piglin.AbstractPiglin;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * 猪灵在主世界不再转化为僵尸猪灵: 拦截 isConverting, 转化条件永不满足,
 * timeInOverworld 不再累加, 也就不会触发 finishConversion.
 */
@Mixin(AbstractPiglin.class)
public abstract class PiglinMixin {

    @Inject(method = "isConverting", at = @At("HEAD"), cancellable = true)
    private void easytweak$noZombify(CallbackInfoReturnable<Boolean> cir) {
        if (ConfigManager.get().MobActivity.Disable_Piglin_Zombify) {
            cir.setReturnValue(false);
        }
    }
}
