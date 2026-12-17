package com.dearxuan.easytweak.util;

import com.dearxuan.easytweak.Constants;
import com.dearxuan.easytweak.config.ConfigManager;
import net.minecraft.resources.Identifier;
import net.minecraft.server.packs.resources.Resource;

import java.util.LinkedHashMap;
import java.util.Map;

/**
 * 注册表补丁注入: 将模组 Jar 内 assets/easytweak/patches/ 下的补丁 JSON
 * 注入到数据包注册表的加载过程.
 *
 * <p>配方补丁以 easytweak 命名空间追加注册; 附魔补丁以原命名空间覆盖原版定义
 * (同 key 放入 Map 即覆盖).</p>
 */
public class RegistryPatches {

    private static final String PATCH_ROOT = "/assets/easytweak/patches/";

    /**
     * 注入配方补丁: assets/easytweak/patches/recipes/<name>.json -> data/easytweak/recipe/<name>.json
     */
    public static Map<Identifier, Resource> injectRecipes(Map<Identifier, Resource> resources) {
        if (!ConfigManager.get().Recipes.Enchanted_Golden_Apple && !ConfigManager.get().Recipes.Budding_Amethyst) {
            return resources;
        }
        resources = ensureMutable(resources);
        injectPatch(resources, "recipes/enchanted_golden_apple.json", "recipe/enchanted_golden_apple.json",
                ConfigManager.get().Recipes.Enchanted_Golden_Apple);
        injectPatch(resources, "recipes/budding_amethyst.json", "recipe/budding_amethyst.json",
                ConfigManager.get().Recipes.Budding_Amethyst);
        return resources;
    }

    /**
     * 覆盖原版附魔定义: assets/easytweak/patches/enchantment/<name>.json -> data/minecraft/enchantment/<name>.json
     */
    public static Map<Identifier, Resource> overrideEnchantments(Map<Identifier, Resource> resources) {
        if (!ConfigManager.get().Enchantment.Disable_Enchantments_Conflict
                && !ConfigManager.get().Enchantment.Better_Crossbow
                && !ConfigManager.get().Enchantment.Real_Infinity) {
            return resources;
        }
        resources = ensureMutable(resources);
        String[] conflictPatched = {
                "sharpness", "smite", "bane_of_arthropods",
                "protection", "fire_protection", "blast_protection", "projectile_protection",
                "depth_strider", "frost_walker",
                "infinity", "mending",
                "multishot", "piercing",
                "riptide"
        };
        for (String name : conflictPatched) {
            // 无限附魔补丁同时承载 Real_Infinity (特殊箭矢不消耗), 需一并注入
            boolean enabled = ConfigManager.get().Enchantment.Disable_Enchantments_Conflict
                    || ("infinity".equals(name) && ConfigManager.get().Enchantment.Real_Infinity);
            injectPatch(resources, "enchantment/" + name + ".json", "enchantment/" + name + ".json", enabled);
        }
        for (String name : new String[]{"power", "punch", "flame"}) {
            injectPatch(resources, "enchantment/" + name + ".json", "enchantment/" + name + ".json",
                    ConfigManager.get().Enchantment.Better_Crossbow);
        }
        return resources;
    }

    private static Map<Identifier, Resource> ensureMutable(Map<Identifier, Resource> resources) {
        if (resources instanceof LinkedHashMap) {
            return resources;
        }
        return new LinkedHashMap<>(resources);
    }

    private static void injectPatch(Map<Identifier, Resource> resources, String patchPath, String registryPath, boolean enabled) {
        if (!enabled) {
            return;
        }
        PatchPackResources.ResourceHolder holder = PatchPackResources.readClasspathResource(PATCH_ROOT + patchPath);
        if (holder == null) {
            Constants.LOG.error("Missing patch resource: {}", patchPath);
            return;
        }
        // 资源 ID 的命名空间决定注册表元素的命名空间: 附魔补丁使用 minecraft 覆盖原版定义,
        // 配方补丁使用 easytweak 追加自定义配方.
        String namespace = patchPath.startsWith("recipes/") ? "easytweak" : "minecraft";
        Identifier id = Identifier.fromNamespaceAndPath(namespace, registryPath);
        resources.put(id, new Resource(PatchPackResources.INSTANCE, holder.supplier()));
        Constants.LOG.debug("Injected registry patch: {}:{}", namespace, registryPath);
    }
}
