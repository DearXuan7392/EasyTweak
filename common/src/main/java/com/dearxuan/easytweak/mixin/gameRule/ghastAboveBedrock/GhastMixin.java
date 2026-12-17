package com.dearxuan.easytweak.mixin.gameRule.ghastAboveBedrock;

import com.dearxuan.easytweak.config.ConfigManager;
import net.minecraft.core.BlockPos;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.monster.Ghast;
import net.minecraft.world.level.LevelAccessor;
import net.minecraft.util.RandomSource;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * 禁止在地狱基岩天花板上方 (y >= 128) 生成恶魂.
 */
@Mixin(Ghast.class)
public class GhastMixin {

    @Inject(method = "checkGhastSpawnRules", at = @At("HEAD"), cancellable = true)
    private static void easytweak$noGhastAboveBedrock(
            EntityType<Ghast> type,
            LevelAccessor level,
            EntitySpawnReason spawnReason,
            BlockPos pos,
            RandomSource random,
            CallbackInfoReturnable<Boolean> cir) {
        if (ConfigManager.get().GameRule.Disable_Ghast_Spawning_Above_Bedrock && pos.getY() >= 128) {
            cir.setReturnValue(false);
        }
    }
}
