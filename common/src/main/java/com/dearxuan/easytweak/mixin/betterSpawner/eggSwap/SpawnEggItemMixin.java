package com.dearxuan.easytweak.mixin.betterSpawner.eggSwap;

import com.dearxuan.easytweak.util.DeathDrops;
import com.llamalad7.mixinextras.sugar.Local;
import net.minecraft.core.BlockPos;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.item.SpawnEggItem;
import net.minecraft.world.item.context.UseOnContext;
import net.minecraft.world.level.Level;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * 对刷怪笼使用刷怪蛋改写怪物类型时, 刷怪笼会掉出原本的刷怪蛋.
 */
@Mixin(SpawnEggItem.class)
public abstract class SpawnEggItemMixin {

    @Inject(
            method = "useOn",
            at = @At(
                    value = "INVOKE",
                    target = "Lnet/minecraft/world/level/Spawner;setEntityId(Lnet/minecraft/world/entity/EntityType;Lnet/minecraft/util/RandomSource;)V"
            )
    )
    private void easytweak$dropEggOnSetEntityId(UseOnContext context, CallbackInfoReturnable<InteractionResult> cir,
                                                @Local(ordinal = 0) Level level, @Local(ordinal = 0) BlockPos blockPos) {
        DeathDrops.dropOriginalSpawnerEgg(level, blockPos);
    }
}
