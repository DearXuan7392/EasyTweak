package com.dearxuan.easytweak.mixin.gameRule.portalPiglin;

import com.dearxuan.easytweak.config.ConfigManager;
import net.minecraft.world.level.block.NetherPortalBlock;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * 移除地狱门的随机刻, 不再刷僵尸猪灵.
 */
@Mixin(NetherPortalBlock.class)
public class NetherPortalBlockMixin {

    @Inject(method = "randomTick", at = @At("HEAD"), cancellable = true)
    private void easytweak$noPiglinSpawn(CallbackInfo ci) {
        if (ConfigManager.get().GameRule.Disable_Nether_Portal_Spawning_Zombified_Piglin) {
            ci.cancel();
        }
    }
}
