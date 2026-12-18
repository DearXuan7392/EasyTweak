## Easy Tweak

There some optional features.

**Only server needs to install**

**Restart the game after modifying ``config/easytweak.yaml`` (or saving in the in-game config GUI) — changes only take effect at startup. A malformed entry is logged, disabled by default, and shown as INVALID in the GUI; restore that entry to default to clear it.**

> If you need any other features, please contact me. Only server-side.

## Configuration & Explain

``` yaml
MobGriefing:
  Disable_Enderman_Pick_Up: false
  Disable_Creeper_Griefing: false
  Disable_Ghast_Griefing: false
  Disable_Zombie_Break_Door: false
GameRule:
  Disable_Nether_Portal_Spawning_Zombified_Piglin: false
  Disable_Bat_Spawning: false
  # Disable ghast spawning above bedrock(y >= 128) in nether
  Disable_Ghast_Spawning_Above_Bedrock: false
  # Don't trample farmland
  Disable_Trample: false
  # Getting player head by killing him/her
  Drop_Player_Head: false
  # Increase the growth speed by 10 times
  Fast_Budding_Amethyst: false
  # Only needs **4 ~ 10** second to save a zombie villager
  Fast_Zombie_Villager_Cure: false
# The following features will take effect immediately:
#     1. Spawners can be mined, but they no longer drop XP. 
#        Instead, they drop the spawn egg inside;
#     2. Right-clicking a spawner with a spawn egg will replace the original spawn egg with the one in your hand, 
#and the spawn egg inside will drop;
#     3. Placing a torch or soul torch on the spawner will disable it;
#     4. When a spawner receive redstone power, it will continuously spawn mobs regardless of player proximity;
#     5. There is a chance for mobs to drop their spawn egg when player kill him. The initial chance is 1%. 
#        "Looting" enchantment can increase the chance to 5%, 10%, 15%. (5% × level);
BetterSpawner:
  # Broken spawners drop the spawner block itself
  Drop_Spawner_Itself: false
  # Breaking a spawner no longer drops experience
  No_Experience: false
  # Mobs killed by players have a chance to drop their spawn egg
  Mob_Drop_Spawn_Egg: false
  # Using a spawn egg on a spawner ejects the original spawn egg
  Egg_Swap_Drop_Original: false
  # Only players entry the range can the spawner working
  Player_Range: 16
  # If the number of mobs exceeds the limit, spawner will stop working
  Max_Nearby_Mobs: 6
  # Min delay between two spawns
  Min_Delay: 200
  # Max delay between two spawns
  Max_Delay: 800
  Spawner_Range: 8
  Spawner_Height: 3
  Spawner_Count: 4
  # Spawner can spawn zombies in each light level
  Disable_Light_Restriction: false
  # Spawner can spawn zombies in water
  Disable_Fluid_Restriction: false
CommandReg:
  # Check the system info, avg tick time and memory used
  Command_Tick: false
Enchantment:
  # Silk touch still conflicts with Fortune.
  Disable_Enchantments_Conflict: false
  # Bow or crossbow with Infinite do not need arrows in the backpack to be used.
  Real_Infinity: false
  # Enchantments of the bow are still work on crossbow.
  Better_Crossbow: false
  # The max cost in anvil is 39.
  Never_Expensive: false
  # The tool with Mending will directly deduct XP instead of durability.
  Better_Mending: false
# It will be better if client has this mod
StackableItem:
  Potions: 1
  Snowball: 16
  Bed: 1
LootTable:
  # Blaze can drop blaze rod although damage source is not player
  Blaze_Drop_Rod: false
  # Wither skeletons can drop coal, bones and skulls although damage source is not player
  Wither_Skeleton_Drops: false
  # Budding amethyst drops itself when mined
  Drop_Budding_Amethyst_Itself: false
MobActivity:
  Disable_Piglin_Zombify: false
  Creeper_Attack_Snow_Golem: false
Recipes:
  # 8 x Gold block + 1 x Apple = Enchanted Golden Apple
  Enchanted_Golden_Apple: false
  # 4 x Amethyst Block = Budding Amethyst
  Budding_Amethyst: false
```