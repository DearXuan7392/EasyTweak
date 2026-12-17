package com.dearxuan.easytweak.mixin.mobGriefing.ghastGriefing;

import com.dearxuan.easytweak.config.ConfigManager;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.projectile.hurtingprojectile.LargeFireball;
import net.minecraft.world.level.Level;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.ModifyArg;

/**
 * 恶魂火球命中时不再破坏方块.
 */
@Mixin(LargeFireball.class)
public abstract class LargeFireballMixin {

    @ModifyArg(
            method = "onHit",
            at = @At(
                    value = "INVOKE",
                    target = "Lnet/minecraft/world/level/Level;explode(Lnet/minecraft/world/entity/Entity;DDDFZLnet/minecraft/world/level/Level$ExplosionInteraction;)V"
            ),
            index = 6
    )
    private Level.ExplosionInteraction easytweak$noGrief(Level.ExplosionInteraction original) {
        if (ConfigManager.get().MobGriefing.Disable_Ghast_Griefing) {
            return Level.ExplosionInteraction.NONE;
        }
        return original;
    }
}
