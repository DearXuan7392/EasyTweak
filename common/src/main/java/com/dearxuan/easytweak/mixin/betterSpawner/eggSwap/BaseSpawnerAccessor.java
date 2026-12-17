package com.dearxuan.easytweak.mixin.betterSpawner.eggSwap;

import net.minecraft.world.level.BaseSpawner;
import net.minecraft.world.level.SpawnData;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.gen.Accessor;

import org.jetbrains.annotations.Nullable;

/**
 * 访问刷怪笼当前的 SpawnData, 用于读取刷怪笼原有怪物类型.
 */
@Mixin(BaseSpawner.class)
public interface BaseSpawnerAccessor {

    @Accessor("nextSpawnData")
    @Nullable
    SpawnData easytweak$getNextSpawnData();
}
