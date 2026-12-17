package com.dearxuan.easytweak.mixin.mobActivity.creeperSnowGolem;

import com.dearxuan.easytweak.config.ConfigManager;
import net.minecraft.world.entity.ai.goal.target.NearestAttackableTargetGoal;
import net.minecraft.world.entity.animal.golem.SnowGolem;
import net.minecraft.world.entity.monster.Creeper;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * 苦力怕主动攻击雪傀儡: 注册目标选择器把雪傀儡加入攻击目标,
 * 后续接近与引爆由原版 SwellGoal / MeleeAttackGoal 完成.
 */
@Mixin(Creeper.class)
public abstract class CreeperTargetMixin {

    @Inject(method = "registerGoals", at = @At("TAIL"))
    private void easytweak$attackSnowGolem(CallbackInfo ci) {
        if (ConfigManager.get().MobActivity.Creeper_Attack_Snow_Golem) {
            ((MobAccessor) this).easytweak$getTargetSelector().addGoal(3,
                    new NearestAttackableTargetGoal<>((Creeper) (Object) this, SnowGolem.class, false));
        }
    }
}
