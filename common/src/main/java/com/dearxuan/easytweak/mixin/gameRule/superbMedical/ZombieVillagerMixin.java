package com.dearxuan.easytweak.mixin.gameRule.superbMedical;

import com.dearxuan.easytweak.config.ConfigManager;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.monster.zombie.ZombieVillager;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Constant;
import org.spongepowered.asm.mixin.injection.ModifyConstant;

/**
 * 加快僵尸村民转化: 喂食金苹果后 4~10 秒完成转化 (原为约 2~5 分钟).
 */
@Mixin(ZombieVillager.class)
public abstract class ZombieVillagerMixin {

    @ModifyConstant(method = "mobInteract", constant = @Constant(intValue = 2401))
    private int easytweak$nextIntBound(int original) {
        return ConfigManager.get().GameRule.Fast_Zombie_Villager_Cure ? 121 : original;
    }

    @ModifyConstant(method = "mobInteract", constant = @Constant(intValue = 3600))
    private int easytweak$baseDelay(int original) {
        return ConfigManager.get().GameRule.Fast_Zombie_Villager_Cure ? 80 : original;
    }
}
