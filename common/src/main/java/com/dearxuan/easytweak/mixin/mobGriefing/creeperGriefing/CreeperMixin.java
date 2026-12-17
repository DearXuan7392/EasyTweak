package com.dearxuan.easytweak.mixin.mobGriefing.creeperGriefing;

import com.dearxuan.easytweak.config.ConfigManager;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.monster.Creeper;
import net.minecraft.world.level.Level;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.ModifyArg;

/**
 * 苦力怕爆炸不再破坏方块, 但仍对生物造成伤害.
 */
@Mixin(Creeper.class)
public abstract class CreeperMixin {

    @ModifyArg(
            method = "explodeCreeper",
            at = @At(
                    value = "INVOKE",
                    target = "Lnet/minecraft/server/level/ServerLevel;explode(Lnet/minecraft/world/entity/Entity;DDDFLnet/minecraft/world/level/Level$ExplosionInteraction;)V"
            ),
            index = 5
    )
    private Level.ExplosionInteraction easytweak$noGrief(Level.ExplosionInteraction original) {
        if (ConfigManager.get().MobGriefing.Disable_Creeper_Griefing) {
            return Level.ExplosionInteraction.NONE;
        }
        return original;
    }
}
