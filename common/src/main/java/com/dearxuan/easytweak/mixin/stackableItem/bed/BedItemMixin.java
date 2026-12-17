package com.dearxuan.easytweak.mixin.stackableItem.bed;

import com.dearxuan.easytweak.config.ConfigManager;
import net.minecraft.world.item.BedItem;
import net.minecraft.world.item.Item;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.ModifyArg;

/**
 * 床可堆叠.
 */
@Mixin(BedItem.class)
public abstract class BedItemMixin {

    @ModifyArg(
            method = "<init>",
            at = @At(
                    value = "INVOKE",
                    target = "Lnet/minecraft/world/item/BlockItem;<init>(Lnet/minecraft/world/level/block/Block;Lnet/minecraft/world/item/Item$Properties;)V"
            ),
            index = 1
    )
    private static Item.Properties easytweak$bedStackSize(Item.Properties properties) {
        properties.stacksTo(ConfigManager.get().StackableItem.Bed);
        return properties;
    }
}
