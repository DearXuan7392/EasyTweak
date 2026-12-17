package com.dearxuan.easytweak.mixin.stackableItem.snowball;

import com.dearxuan.easytweak.config.ConfigManager;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.SnowballItem;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.ModifyArg;

/**
 * 雪球可堆叠.
 */
@Mixin(SnowballItem.class)
public abstract class SnowballItemMixin {

    @ModifyArg(
            method = "<init>",
            at = @At(
                    value = "INVOKE",
                    target = "Lnet/minecraft/world/item/Item;<init>(Lnet/minecraft/world/item/Item$Properties;)V"
            ),
            index = 0
    )
    private static Item.Properties easytweak$snowballStackSize(Item.Properties properties) {
        properties.stacksTo(ConfigManager.get().StackableItem.Snowball);
        return properties;
    }
}
