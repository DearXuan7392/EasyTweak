package com.dearxuan.easytweak.mixin.enchantment.realInfinity;

import com.dearxuan.easytweak.config.ConfigManager;
import com.dearxuan.easytweak.util.EnchantUtil;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.enchantment.Enchantments;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * 真正的无限: 拥有无限附魔的弓与弩在背包没有箭时也能射出普通箭.
 */
@Mixin(Player.class)
public abstract class PlayerMixin {

    @Inject(method = "getProjectile", at = @At("RETURN"), cancellable = true)
    private void easytweak$realInfinity(ItemStack heldWeapon, CallbackInfoReturnable<ItemStack> cir) {
        if (!ConfigManager.get().Enchantment.Real_Infinity) {
            return;
        }
        if (!cir.getReturnValue().isEmpty()) {
            return;
        }
        if (EnchantUtil.levelIn(heldWeapon, Enchantments.INFINITY) > 0) {
            cir.setReturnValue(new ItemStack(Items.ARROW));
        }
    }
}
