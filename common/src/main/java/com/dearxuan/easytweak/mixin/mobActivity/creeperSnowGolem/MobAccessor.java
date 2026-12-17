package com.dearxuan.easytweak.mixin.mobActivity.creeperSnowGolem;

import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.goal.GoalSelector;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.gen.Accessor;

/**
 * 访问 Mob 的目标选择器, 用于给苦力怕追加攻击目标.
 */
@Mixin(Mob.class)
public interface MobAccessor {

    @Accessor("targetSelector")
    GoalSelector easytweak$getTargetSelector();
}
