package com.dearxuan.easytweak.mixin.betterSpawner.customParams;

import com.dearxuan.easytweak.config.ConfigManager;
import com.dearxuan.easytweak.config.ModConfig;
import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import com.llamalad7.mixinextras.sugar.Local;
import com.mojang.serialization.Codec;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.BaseSpawner;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.storage.ValueInput;
import net.minecraft.world.phys.Vec3;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

import java.util.Optional;

/**
 * 刷怪笼参数自定义: 激活范围 / 附近实体上限 / 刷怪间隔 / 刷怪范围 / 刷怪高度 / 刷怪数量.
 * 类构造与 NBT 加载时都会重新应用配置, 避免老刷怪笼保持旧参数.
 */
@Mixin(BaseSpawner.class)
public abstract class BaseSpawnerMixin {

    @Shadow
    private int requiredPlayerRange;

    @Shadow
    private int maxNearbyEntities;

    @Shadow
    private int minSpawnDelay;

    @Shadow
    private int maxSpawnDelay;

    @Shadow
    private int spawnCount;

    @Shadow
    private int spawnRange;

    @Unique
    private boolean easytweak$heightModified = false;

    @Unique
    private int easytweak$heightNextInt = 3;

    @Unique
    private int easytweak$heightMinus = 1;

    @Inject(method = "<init>", at = @At("RETURN"))
    private void easytweak$onInit(CallbackInfo ci) {
        this.easytweak$applyConfig();
    }

    @Inject(method = "load", at = @At("RETURN"))
    private void easytweak$onLoad(Level level, BlockPos pos, ValueInput input, CallbackInfo ci) {
        this.easytweak$applyConfig();
    }

    @Unique
    private void easytweak$applyConfig() {
        ModConfig.BetterSpawner cfg = ConfigManager.get().BetterSpawner;
        if (cfg.Player_Range == 16
                && cfg.Max_Nearby == 6
                && cfg.Min_Delay == 200
                && cfg.Max_Delay == 800
                && cfg.Spawner_Range == 8
                && cfg.Spawner_Height == 3
                && cfg.Spawner_Count == 4) {
            return;
        }
        this.requiredPlayerRange = cfg.Player_Range;
        this.maxNearbyEntities = cfg.Max_Nearby;
        this.minSpawnDelay = cfg.Min_Delay;
        this.maxSpawnDelay = cfg.Max_Delay;
        this.spawnCount = cfg.Spawner_Count;
        this.spawnRange = cfg.Spawner_Range / 2;
        // 刷怪高度取奇数, 保持与原版 nextInt(3) - 1 的对称分布一致
        int height = cfg.Spawner_Height;
        if (height % 2 == 0 && height > 0) {
            height -= 1;
        }
        this.easytweak$heightNextInt = height;
        this.easytweak$heightMinus = height / 2;
        this.easytweak$heightModified = true;
    }

    /**
     * 自定义刷怪高度: 原版生成位置计算位于 lambda 中无法可靠注入,
     * 改为拦截 SpawnData 的 Pos 读取, 未配置固定位置时自行计算坐标.
     */
    @WrapOperation(
            method = "serverTick",
            at = @At(
                    value = "INVOKE",
                    target = "Lnet/minecraft/world/level/storage/ValueInput;read(Ljava/lang/String;Lcom/mojang/serialization/Codec;)Ljava/util/Optional;"
            )
    )
    private Optional<Vec3> easytweak$customSpawnHeight(
            ValueInput input,
            String key,
            Codec<Vec3> codec,
            Operation<Optional<Vec3>> original,
            @Local(argsOnly = true) BlockPos pos,
            @Local(ordinal = 0) RandomSource random) {
        Optional<Vec3> result = original.call(input, key, codec);
        if (this.easytweak$heightModified && result.isEmpty()) {
            return Optional.of(new Vec3(
                    pos.getX() + (random.nextDouble() - random.nextDouble()) * this.spawnRange + 0.5,
                    pos.getY() + random.nextInt(this.easytweak$heightNextInt) - this.easytweak$heightMinus,
                    pos.getZ() + (random.nextDouble() - random.nextDouble()) * this.spawnRange + 0.5
            ));
        }
        return result;
    }
}
