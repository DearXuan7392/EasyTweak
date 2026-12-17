package com.dearxuan.easytweak.util;

import com.dearxuan.easytweak.config.ConfigManager;
import com.dearxuan.easytweak.mixin.betterSpawner.eggSwap.BaseSpawnerAccessor;
import net.minecraft.core.BlockPos;
import net.minecraft.core.GlobalPos;
import net.minecraft.core.Holder;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.Containers;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.SpawnEggItem;
import net.minecraft.world.item.component.ResolvableProfile;
import net.minecraft.world.item.enchantment.Enchantments;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.SpawnData;
import net.minecraft.world.level.block.entity.SpawnerBlockEntity;

import java.util.Optional;

/**
 * 死亡掉落类功能的共用实现, 供 Fabric/NeoForge 两端的事件处理器调用.
 */
public class DeathDrops {

    /**
     * 玩家被其他玩家击杀时, 在死亡地点掉落其头颅.
     * 注意: NeoForge 的 LivingDeathEvent 在 die() 写入 lastDeathLocation 之前触发,
     * 不能依赖 getLastDeathLocation, 死亡时刻的实体位置即死亡地点.
     */
    public static void onPlayerDeath(Player player, DamageSource source) {
        if (!ConfigManager.get().GameRule.Drop_Player_Head) {
            return;
        }
        if (!(source.getEntity() instanceof Player)) {
            return;
        }
        String name = player.getName().getString();
        ItemStack head = new ItemStack(Items.PLAYER_HEAD, 1);
        head.set(DataComponents.PROFILE, ResolvableProfile.createUnresolved(name));
        GlobalPos deathPos = GlobalPos.of(player.level().dimension(), player.blockPosition());
        BlockPos blockPos = deathPos.pos();
        Containers.dropItemStack(player.level(), blockPos.getX() + 0.5, blockPos.getY() + 0.5, blockPos.getZ() + 0.5, head);
    }

    /**
     * 怪物被玩家击杀时, 按抢夺等级有概率掉落对应刷怪蛋.
     */
    public static void onMobDeath(Mob mob, DamageSource source) {
        if (!ConfigManager.get().BetterSpawner.Mob_Drop_Spawn_Egg) {
            return;
        }
        if (!(source.getEntity() instanceof Player player)) {
            return;
        }
        int level = EnchantUtil.levelIn(player.getMainHandItem(), Enchantments.LOOTING);
        if (level <= 0) {
            level = 1;
        } else {
            level *= 3;
        }
        int random = mob.getRandom().nextInt(100);
        // 附魔等级: 0, 1, 2, 3. 掉落概率: 1%, 3%, 6%, 9%
        if (random >= level) {
            return;
        }
        if (!(mob.level() instanceof ServerLevel serverLevel)) {
            return;
        }
        Optional<Holder<Item>> egg = SpawnEggItem.byId(mob.getType());
        if (egg.isEmpty()) {
            return;
        }
        ItemStack stack = new ItemStack(egg.get().value());
        serverLevel.addFreshEntity(new ItemEntity(serverLevel, mob.getX(), mob.getY(), mob.getZ(), stack));
    }

    /**
     * 对刷怪笼使用刷怪蛋时, 掉出原本的刷怪蛋.
     */
    public static void dropOriginalSpawnerEgg(Level level, BlockPos pos) {
        if (!ConfigManager.get().BetterSpawner.Egg_Swap_Drop_Original) {
            return;
        }
        if (!(level.getBlockEntity(pos) instanceof SpawnerBlockEntity spawnerBlockEntity)) {
            return;
        }
        SpawnData spawnData = ((BaseSpawnerAccessor) spawnerBlockEntity.getSpawner()).easytweak$getNextSpawnData();
        if (spawnData == null) {
            return;
        }
        CompoundTag entityTag = spawnData.getEntityToSpawn();
        Optional<String> id = entityTag.getString("id");
        if (id.isEmpty()) {
            return;
        }
        Optional<EntityType<?>> type = BuiltInRegistries.ENTITY_TYPE.getOptional(Identifier.parse(id.get()));
        if (type.isEmpty()) {
            return;
        }
        Optional<Holder<Item>> egg = SpawnEggItem.byId(type.get());
        if (egg.isEmpty()) {
            return;
        }
        ItemStack stack = new ItemStack(egg.get().value());
        Containers.dropItemStack(level, pos.getX() + 0.5, pos.getY() + 0.5, pos.getZ() + 0.5, stack);
    }

    private DeathDrops() {
    }
}
