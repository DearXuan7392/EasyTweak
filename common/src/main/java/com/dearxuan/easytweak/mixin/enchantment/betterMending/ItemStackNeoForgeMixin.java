package com.dearxuan.easytweak.mixin.enchantment.betterMending;

import com.dearxuan.easytweak.config.ConfigManager;
import com.dearxuan.easytweak.util.EnchantUtil;
import com.llamalad7.mixinextras.sugar.Local;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.enchantment.Enchantments;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.ModifyArg;

/**
 * NeoForge 端: 强化经验修补.
 * NeoForge 将 hurtAndBreak 的实体参数泛化为 LivingEntity, 原版 ServerPlayer 重载
 * 仅做委托且内部无 applyDamage 调用, 因此注入 NeoForge 新增的 LivingEntity 重载.
 */
@Mixin(ItemStack.class)
public abstract class ItemStackNeoForgeMixin {

    /**
     * 经验修补消耗经验的奇偶补偿, 与原版 1 经验 = 2 耐久的规则对齐.
     */
    @Unique
    private int easytweak$nextAdditionExperience = 1;

    @ModifyArg(
            method = "hurtAndBreak(ILnet/minecraft/server/level/ServerLevel;Lnet/minecraft/world/entity/LivingEntity;Ljava/util/function/Consumer;)V",
            at = @At(
                    value = "INVOKE",
                    target = "Lnet/minecraft/world/item/ItemStack;applyDamage(ILnet/minecraft/world/entity/LivingEntity;Ljava/util/function/Consumer;)V"
            ),
            index = 0
    )
    private int easytweak$betterMending(int newDamage, @Local(argsOnly = true, ordinal = 0) LivingEntity entity) {
        ServerPlayer player = entity instanceof ServerPlayer serverPlayer ? serverPlayer : null;
        if (!ConfigManager.get().Enchantment.Better_Mending
                || newDamage <= 0
                || player == null
                || !((ItemStack) (Object) this).isDamageableItem()
                || player.totalExperience <= 0
                || EnchantUtil.levelIn((ItemStack) (Object) this, Enchantments.MENDING) <= 0) {
            return newDamage;
        }
        // 26.1 的 hurtAndBreak 向 applyDamage 传入的是总损坏值 (当前损坏 + 本次增量), 不是增量
        int totalDamage = newDamage;
        int needExp = totalDamage / 2;
        if (totalDamage % 2 == 1) {
            needExp += this.easytweak$nextAdditionExperience;
            this.easytweak$nextAdditionExperience = 1 - this.easytweak$nextAdditionExperience;
        }
        if (needExp < player.totalExperience) {
            player.giveExperiencePoints(-needExp);
            return 0;
        }
        // 经验不足: 消耗全部可用经验做部分修复 (26.1 的 ServerPlayer.setExperiencePoints
        // 只调整当前级进度而非总经验, 因此用负数扣减归零)
        int repaired = player.totalExperience * 2;
        player.giveExperiencePoints(-player.totalExperience);
        return Math.max(0, totalDamage - repaired);
    }
}
