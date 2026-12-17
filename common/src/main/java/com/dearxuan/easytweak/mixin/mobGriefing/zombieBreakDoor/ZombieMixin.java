package com.dearxuan.easytweak.mixin.mobGriefing.zombieBreakDoor;

import com.dearxuan.easytweak.config.ConfigManager;
import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.ai.goal.GoalSelector;
import net.minecraft.world.entity.monster.zombie.Zombie;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * 僵尸不再破门: 禁止添加 BreakDoorGoal, 并让 canBreakDoors 恒为 false.
 */
@Mixin(Zombie.class)
public abstract class ZombieMixin {

    /**
     * 拦截 setCanBreakDoors 中的 addGoal 调用, 破门目标永远不会被添加.
     */
    @WrapOperation(
            method = "setCanBreakDoors",
            at = @At(
                    value = "INVOKE",
                    target = "Lnet/minecraft/world/entity/ai/goal/GoalSelector;addGoal(ILnet/minecraft/world/entity/ai/goal/Goal;)V"
            )
    )
    private void easytweak$noDoorBreakingGoal(GoalSelector instance, int priority, Goal goal, Operation<Void> original) {
        if (!ConfigManager.get().MobGriefing.Disable_Zombie_Break_Door) {
            original.call(instance, priority, goal);
        }
    }

    @Inject(method = "canBreakDoors", at = @At("HEAD"), cancellable = true)
    private void easytweak$canBreakDoors(CallbackInfoReturnable<Boolean> cir) {
        if (ConfigManager.get().MobGriefing.Disable_Zombie_Break_Door) {
            cir.setReturnValue(false);
        }
    }
}
