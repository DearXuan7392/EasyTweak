package com.dearxuan.easytweak.util;

import com.dearxuan.easytweak.Constants;
import com.dearxuan.easytweak.config.ConfigManager;
import com.dearxuan.easytweak.config.ModConfig;
import com.google.gson.Gson;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import net.minecraft.resources.Identifier;
import net.minecraft.server.packs.resources.Resource;

import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.function.Consumer;

/**
 * 注册表补丁注入.
 *
 * <p>配方补丁: 将模组 Jar 内 assets/easytweak/patches/recipes/ 下的静态 JSON
 * 以 easytweak 命名空间追加注册.</p>
 *
 * <p>附魔补丁: 运行时读取加载到的原版定义, 按开关做最小字段修改后同 key 覆盖,
 * 保证补丁始终跟随当前版本的原版数值, 且各开关的修改互不越权.</p>
 */
public class RegistryPatches {

    private static final String PATCH_ROOT = "/assets/easytweak/patches/";
    private static final String BOW_CROSSBOW = "#easytweak:bow_crossbow";
    private static final Gson GSON = new Gson();

    /** 仅移除互斥的附魔. infinity 的三处修改单独组合处理; mending 在 26.1 无 exclusive_set, 无需补丁. */
    private static final String[] CONFLICT_PATCHED = {
            "sharpness", "smite", "bane_of_arthropods",
            "protection", "fire_protection", "blast_protection", "projectile_protection",
            "depth_strider", "frost_walker",
            "multishot", "piercing",
            "riptide"
    };

    /**
     * 注入配方补丁: assets/easytweak/patches/recipes/<name>.json -> data/easytweak/recipe/<name>.json
     */
    public static Map<Identifier, Resource> injectRecipes(Map<Identifier, Resource> resources) {
        if (!ConfigManager.get().Recipes.Enchanted_Golden_Apple && !ConfigManager.get().Recipes.Budding_Amethyst) {
            return resources;
        }
        resources = ensureMutable(resources);
        injectRecipe(resources, "enchanted_golden_apple", ConfigManager.get().Recipes.Enchanted_Golden_Apple);
        injectRecipe(resources, "budding_amethyst", ConfigManager.get().Recipes.Budding_Amethyst);
        return resources;
    }

    /**
     * 覆盖原版附魔定义, 三处修改按开关各自归属:
     * <ul>
     *   <li>移除 exclusive_set -> 仅 Disable_Enchantments_Conflict;</li>
     *   <li>supported_items 扩展到弩 -> Better_Crossbow (infinity 另可由 Real_Infinity 解锁);</li>
     *   <li>ammo_use 谓词改为箭矢 tag (特殊箭不消耗) -> 仅 Real_Infinity.</li>
     * </ul>
     */
    public static Map<Identifier, Resource> overrideEnchantments(Map<Identifier, Resource> resources) {
        ModConfig.Enchantment cfg = ConfigManager.get().Enchantment;
        if (!cfg.Disable_Enchantments_Conflict && !cfg.Better_Crossbow && !cfg.Real_Infinity) {
            return resources;
        }
        resources = ensureMutable(resources);
        if (cfg.Disable_Enchantments_Conflict) {
            for (String name : CONFLICT_PATCHED) {
                transform(resources, name, json -> json.remove("exclusive_set"));
            }
        }
        if (cfg.Better_Crossbow) {
            for (String name : new String[]{"power", "punch", "flame"}) {
                transform(resources, name, json -> json.addProperty("supported_items", BOW_CROSSBOW));
            }
        }
        transform(resources, "infinity", json -> {
            if (cfg.Disable_Enchantments_Conflict) {
                json.remove("exclusive_set");
            }
            if (cfg.Better_Crossbow || cfg.Real_Infinity) {
                json.addProperty("supported_items", BOW_CROSSBOW);
            }
            if (cfg.Real_Infinity) {
                widenAmmoUse(json);
            }
        });
        return resources;
    }

    /** 读取原版定义 JSON, 应用修改后重新包装为 Resource 覆盖原 key. */
    private static void transform(Map<Identifier, Resource> resources, String name, Consumer<JsonObject> editor) {
        Identifier id = Identifier.fromNamespaceAndPath("minecraft", "enchantment/" + name + ".json");
        Resource original = resources.get(id);
        if (original == null) {
            // 定义被数据包移除时不再强行注入
            return;
        }
        try (InputStream stream = original.open()) {
            JsonObject json = JsonParser.parseReader(new InputStreamReader(stream, StandardCharsets.UTF_8)).getAsJsonObject();
            editor.accept(json);
            byte[] bytes = GSON.toJson(json).getBytes(StandardCharsets.UTF_8);
            resources.put(id, new Resource(PatchPackResources.INSTANCE, new PatchPackResources.ResourceHolder(bytes).supplier()));
            Constants.LOG.debug("Transformed enchantment definition: {}", id);
        } catch (Exception e) {
            Constants.LOG.error("Failed to transform enchantment definition " + id, e);
        }
    }

    /** 将 ammo_use 效果的物品谓词从单物品 arrow 放宽为箭矢 tag, 使特殊箭矢同样不消耗. */
    private static void widenAmmoUse(JsonObject json) {
        JsonObject effects = childObject(json, "effects");
        if (effects == null) {
            return;
        }
        JsonElement ammoUse = effects.get("minecraft:ammo_use");
        if (ammoUse == null || !ammoUse.isJsonArray()) {
            return;
        }
        for (JsonElement element : ammoUse.getAsJsonArray()) {
            if (!element.isJsonObject()) {
                continue;
            }
            JsonObject requirements = childObject(element.getAsJsonObject(), "requirements");
            JsonObject predicate = requirements == null ? null : childObject(requirements, "predicate");
            if (predicate != null && predicate.has("items")) {
                predicate.addProperty("items", "#minecraft:arrows");
            }
        }
    }

    private static JsonObject childObject(JsonObject parent, String key) {
        JsonElement element = parent.get(key);
        return element != null && element.isJsonObject() ? element.getAsJsonObject() : null;
    }

    private static Map<Identifier, Resource> ensureMutable(Map<Identifier, Resource> resources) {
        if (resources instanceof LinkedHashMap) {
            return resources;
        }
        return new LinkedHashMap<>(resources);
    }

    private static void injectRecipe(Map<Identifier, Resource> resources, String name, boolean enabled) {
        if (!enabled) {
            return;
        }
        PatchPackResources.ResourceHolder holder = PatchPackResources.readClasspathResource(PATCH_ROOT + "recipes/" + name + ".json");
        if (holder == null) {
            Constants.LOG.error("Missing patch resource: recipes/{}.json", name);
            return;
        }
        Identifier id = Identifier.fromNamespaceAndPath("easytweak", "recipe/" + name + ".json");
        resources.put(id, new Resource(PatchPackResources.INSTANCE, holder.supplier()));
        Constants.LOG.debug("Injected registry patch: {}", id);
    }
}