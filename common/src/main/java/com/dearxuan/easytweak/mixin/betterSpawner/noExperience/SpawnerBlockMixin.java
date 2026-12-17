package com.dearxuan.easytweak.mixin.betterSpawner.noExperience;

import com.dearxuan.easytweak.config.ConfigManager;
import net.minecraft.world.level.block.SpawnerBlock;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.ModifyVariable;

/**
 * 挖掘刷怪笼不再掉落经验.
 */
@Mixin(SpawnerBlock.class)
public abstract class SpawnerBlockMixin {

    @ModifyVariable(
            method = "spawnAfterBreak",
            at = @At("HEAD"),
            ordinal = 0
    )
    private boolean easytweak$noExperience(boolean dropExperience) {
        if (ConfigManager.get().BetterSpawner.No_Experience) {
            return false;
        }
        return dropExperience;
    }
}
