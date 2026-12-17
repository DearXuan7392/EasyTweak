package com.dearxuan.easytweak.mixin.enchantment.neverExpensive;

import com.dearxuan.easytweak.config.ConfigManager;
import net.minecraft.world.inventory.AnvilMenu;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.ModifyArg;

/**
 * Fabric 端: 铁砧花费上限 39 级 (原版逻辑位于 createResult).
 * 最终花费钳到 39 后, "过于昂贵" (cost >= 40) 永不命中,
 * REPAIR_COST 累积值的所有下游用途 (下一次合成的 tax) 也一并被钳制, 无需额外注入.
 */
@Mixin(AnvilMenu.class)
public abstract class AnvilMenuMixin {

    @ModifyArg(
            method = "createResult",
            at = @At(
                    value = "INVOKE",
                    target = "Lnet/minecraft/util/Mth;clamp(JJJ)J"
            ),
            index = 0
    )
    private long easytweak$cappedLevelCost(long original) {
        if (ConfigManager.get().Enchantment.Never_Expensive) {
            return Math.min(original, 39);
        }
        return original;
    }
}