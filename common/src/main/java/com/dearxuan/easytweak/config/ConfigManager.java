package com.dearxuan.easytweak.config;

import com.dearxuan.easytweak.Constants;
import com.dearxuan.easytweak.config.retention.EasyConfig;
import com.dearxuan.easytweak.config.retention.Value;
import com.google.gson.Gson;
import com.google.gson.JsonObject;
import net.minecraft.client.resources.language.I18n;
import net.minecraft.locale.Language;
import org.yaml.snakeyaml.DumperOptions;
import org.yaml.snakeyaml.LoaderOptions;
import org.yaml.snakeyaml.Yaml;
import org.yaml.snakeyaml.constructor.Constructor;
import org.yaml.snakeyaml.nodes.Tag;
import org.yaml.snakeyaml.representer.Representer;

import java.io.InputStream;
import java.io.InputStreamReader;
import java.lang.reflect.Field;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.HashMap;
import java.util.Map;
import java.util.Set;

/**
 * 配置访问入口. 运行时功能读取 {@link #get()} 返回的启动冻结快照, 与 Mixin 注入决策一致.
 * 界面编辑使用 {@link #loadEditable()} 的副本, 保存后才写入磁盘, 修改需重启才会生效.
 */
public class ConfigManager {

    private static final Path CONFIG_FILE = Path.of("config", Constants.MOD_ID + ".yaml");
    private static final Map<String, String> EN_US_FALLBACK_MAP = new HashMap<>();

    static {
        // 读取 Jar 内置的 assets/easytweak/lang/en_us.json 作为底层兜底 (专用服务端没有客户端 I18n)
        try (InputStream stream = ConfigManager.class.getResourceAsStream("/assets/easytweak/lang/en_us.json")) {
            if (stream != null) {
                JsonObject json = new Gson().fromJson(new InputStreamReader(stream, StandardCharsets.UTF_8), JsonObject.class);
                json.entrySet().forEach(entry -> EN_US_FALLBACK_MAP.put(entry.getKey(), entry.getValue().getAsString()));
            }
        } catch (Exception e) {
            Constants.LOG.error("Failed to load bundled lang fallback", e);
        }
    }

    /** 启动时的配置快照, 游戏运行期间保持不变. */
    public static ModConfig get() {
        return LaunchConfig.getStartupConfig();
    }

    /** 供界面编辑的可变副本. */
    public static ModConfig loadEditable() {
        return LaunchConfig.loadEditable();
    }

    /** 当前磁盘配置是否与启动快照不同. */
    public static boolean isDirty() {
        return LaunchConfig.isDirty();
    }

    /** 启动时解析失败的配置项 (全限定名 "分类.字段"). */
    public static Set<String> getInvalidKeys() {
        return LaunchConfig.getInvalidKeys();
    }

    public static String getTranslationWithFallback(String key) {
        try {
            Language language = Language.getInstance();
            if (language.has(key)) {
                return I18n.get(key);
            }
        } catch (Throwable ignored) {
        }

        return EN_US_FALLBACK_MAP.getOrDefault(key, key);
    }

    /**
     * 生成带注释的 YAML 文本. 注释取自语言键 "easytweak.<分类>.<配置项>".
     */
    public static String generateYamlString(ModConfig config) {
        try {
            DumperOptions options = new DumperOptions();
            options.setDefaultFlowStyle(DumperOptions.FlowStyle.BLOCK);
            options.setPrettyFlow(true);

            Representer representer = new Representer(options);
            representer.addClassTag(ModConfig.class, Tag.MAP);

            Yaml yaml = new Yaml(new Constructor(ModConfig.class, new LoaderOptions()), representer, options);
            String rawYaml = yaml.dump(config);

            StringBuilder result = new StringBuilder();
            result.append("# EasyTweak Configuration File\n\n");

            // 跟踪缩进, 得到每个叶子字段所属的分类
            String parent = null;
            int parentIndent = -1;
            for (String line : rawYaml.split("\n")) {
                if (line.isBlank()) {
                    result.append(line).append("\n");
                    continue;
                }
                int indent = line.length() - line.stripLeading().length();
                if (indent <= parentIndent) {
                    parent = null;
                    parentIndent = -1;
                }
                String stripped = line.strip();
                int colon = stripped.indexOf(':');
                if (colon <= 0) {
                    result.append(line).append("\n");
                    continue;
                }
                String key = stripped.substring(0, colon).trim();
                boolean isCategory = stripped.endsWith(":");
                if (isCategory) {
                    parent = key;
                    parentIndent = indent;
                    String translated = getTranslationWithFallback("easytweak." + key);
                    if (!translated.equals("easytweak." + key)) {
                        result.append("# ").append(translated).append("\n");
                    }
                    result.append(line).append("\n");
                    continue;
                }
                if (parent != null) {
                    appendFieldComments(result, parent, key);
                }
                result.append(line).append("\n");
            }
            return result.toString();
        } catch (Exception e) {
            Constants.LOG.error("Failed to generate config yaml", e);
            return "";
        }
    }

    private static void appendFieldComments(StringBuilder result, String category, String key) {
        Field field;
        try {
            field = findField(ModConfig.class, category).getType().getDeclaredField(key);
        } catch (Exception e) {
            return;
        }
        EasyConfig anno = field.getAnnotation(EasyConfig.class);
        if (anno == null) {
            return;
        }
        String nameKey = "easytweak." + category + "." + key;
        String tooltipKey = anno.tooltip().equals("<modid>.<name>.tooltip")
                ? nameKey + ".tooltip"
                : anno.tooltip();

        String translatedName = getTranslationWithFallback(nameKey);
        if (!translatedName.equals(nameKey)) {
            result.append("# ").append(translatedName).append("\n");
        }
        String translatedTooltip = getTranslationWithFallback(tooltipKey);
        if (!translatedTooltip.equals(tooltipKey)) {
            for (String tooltipLine : translatedTooltip.split("\n")) {
                result.append("# ").append(tooltipLine).append("\n");
            }
        }
        if (isNumericType(field.getType())) {
            Value value = anno.value();
            if (value.defined()) {
                result.append("# Range: [").append(value.min()).append(" ~ ").append(value.max()).append("]\n");
            }
        }
    }

    private static Field findField(Class<?> owner, String name) throws NoSuchFieldException {
        for (Field field : owner.getDeclaredFields()) {
            if (field.getName().equals(name)) {
                return field;
            }
        }
        throw new NoSuchFieldException(name);
    }

    private static boolean isNumericType(Class<?> type) {
        return type == int.class || type == Integer.class
                || type == long.class || type == Long.class
                || type == float.class || type == Float.class
                || type == double.class || type == Double.class;
    }

    /** 保存配置到磁盘. */
    public static void save(ModConfig config) {
        try {
            Files.createDirectories(CONFIG_FILE.getParent());
            String content = generateYamlString(config);
            Files.writeString(CONFIG_FILE, content, StandardCharsets.UTF_8);
        } catch (Exception e) {
            Constants.LOG.error("Failed to save config", e);
        }
    }
}
