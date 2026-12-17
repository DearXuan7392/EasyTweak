package com.dearxuan.easytweak.mixin.stackableItem.potions;

import com.dearxuan.easytweak.config.ConfigManager;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.PotionItem;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.ModifyArg;

/**
 * 药水 (普通/喷溅/滞留) 可堆叠. 喷溅与滞留药水的构造器会委托到 PotionItem.
 */
@Mixin(PotionItem.class)
public abstract class PotionItemMixin {

    @ModifyArg(
            method = "<init>",
            at = @At(
                    value = "INVOKE",
                    target = "Lnet/minecraft/world/item/Item;<init>(Lnet/minecraft/world/item/Item$Properties;)V"
            ),
            index = 0
    )
    private static Item.Properties easytweak$potionStackSize(Item.Properties properties) {
        properties.stacksTo(ConfigManager.get().StackableItem.Potions);
        return properties;
    }
}
