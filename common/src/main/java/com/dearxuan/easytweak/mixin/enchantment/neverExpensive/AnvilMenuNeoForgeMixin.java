package com.dearxuan.easytweak.mixin.enchantment.neverExpensive;

import com.dearxuan.easytweak.config.ConfigManager;
import com.dearxuan.easytweak.util.AnvilCostHelper;
import net.minecraft.util.Mth;
import net.minecraft.world.inventory.AnvilMenu;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.ModifyArg;

/**
 * NeoForge 端: 铁砧花费上限 39 级.
 * NeoForge 将原版 createResult 的逻辑移入了 createResultInternal.
 */
@Mixin(AnvilMenu.class)
public abstract class AnvilMenuNeoForgeMixin {

    @ModifyArg(
            method = "createResultInternal",
            at = @At(
                    value = "INVOKE",
                    target = "Lnet/minecraft/util/Mth;clamp(JJJ)J"
            ),
            index = 0
    )
    private long easytweak$cappedLevelCost(long original) {
        if (ConfigManager.get().Enchantment.Never_Expensive) {
            return AnvilCostHelper.capLevelCost(original);
        }
        return original;
    }

    @ModifyArg(
            method = "createResultInternal",
            at = @At(
                    value = "INVOKE",
                    target = "Lnet/minecraft/world/inventory/AnvilMenu;calculateIncreasedRepairCost(I)I"
            ),
            index = 0
    )
    private int easytweak$cappedRepairCost(int original) {
        if (ConfigManager.get().Enchantment.Never_Expensive) {
            return AnvilCostHelper.capRepairCost(original);
        }
        return original;
    }
}
