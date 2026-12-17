package com.dearxuan.easytweak.mixin.gameRule.fastAmethyst;

import com.dearxuan.easytweak.config.ConfigManager;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.block.AmethystClusterBlock;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.BuddingAmethystBlock;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.material.Fluids;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * 加快紫水晶母岩生长: 跳过原版 1/5 的随机门限, 每个随机刻必定尝试生长一次.
 */
@Mixin(BuddingAmethystBlock.class)
public class BuddingAmethystMixin {

    private static final Direction[] easytweak$DIRECTIONS = Direction.values();

    @Inject(method = "randomTick", at = @At("HEAD"), cancellable = true)
    private void easytweak$fastGrow(BlockState state, ServerLevel level, BlockPos pos, RandomSource random, CallbackInfo ci) {
        if (!ConfigManager.get().GameRule.Fast_Budding_Amethyst) {
            return;
        }
        Direction growDirection = easytweak$DIRECTIONS[random.nextInt(easytweak$DIRECTIONS.length)];
        BlockPos growPos = pos.relative(growDirection);
        BlockState relativeState = level.getBlockState(growPos);
        Block nextStage = null;
        if (BuddingAmethystBlock.canClusterGrowAtState(relativeState)) {
            nextStage = Blocks.SMALL_AMETHYST_BUD;
        } else if (relativeState.is(Blocks.SMALL_AMETHYST_BUD) && relativeState.getValue(AmethystClusterBlock.FACING) == growDirection) {
            nextStage = Blocks.MEDIUM_AMETHYST_BUD;
        } else if (relativeState.is(Blocks.MEDIUM_AMETHYST_BUD) && relativeState.getValue(AmethystClusterBlock.FACING) == growDirection) {
            nextStage = Blocks.LARGE_AMETHYST_BUD;
        } else if (relativeState.is(Blocks.LARGE_AMETHYST_BUD) && relativeState.getValue(AmethystClusterBlock.FACING) == growDirection) {
            nextStage = Blocks.AMETHYST_CLUSTER;
        }

        if (nextStage != null) {
            BlockState targetState = nextStage.defaultBlockState()
                    .setValue(AmethystClusterBlock.FACING, growDirection)
                    .setValue(AmethystClusterBlock.WATERLOGGED, relativeState.getFluidState().is(Fluids.WATER));
            level.setBlockAndUpdate(growPos, targetState);
        }
        ci.cancel();
    }
}
