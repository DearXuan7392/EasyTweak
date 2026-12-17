package com.dearxuan.easytweak.mixin.mobGriefing.endermanPickUp;

import com.dearxuan.easytweak.config.ConfigManager;
import net.minecraft.world.entity.monster.EnderMan;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * 末影人不再搬运方块.
 */
@Mixin(targets = "net.minecraft.world.entity.monster.EnderMan$EndermanTakeBlockGoal")
public abstract class EnderManTakeBlockGoalMixin {

    @Inject(method = "canUse", at = @At("HEAD"), cancellable = true)
    private void easytweak$disablePickUp(CallbackInfoReturnable<Boolean> cir) {
        if (ConfigManager.get().MobGriefing.Disable_Enderman_Pick_Up) {
            cir.setReturnValue(false);
        }
    }
}
