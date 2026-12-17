package com.dearxuan.easytweak.config;

import com.dearxuan.easytweak.config.retention.EasyConfig;
import com.dearxuan.easytweak.config.retention.Value;

import java.io.IOException;
import java.lang.reflect.Field;
import java.lang.reflect.Modifier;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Collections;
import java.util.HashMap;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;

/**
 * 启动期配置解析器. 不依赖任何 Minecraft 类或日志框架, 因此在 Mixin 配置插件初始化阶段即可使用.
 *
 * <p>负责三件事: 以手写解析器读取磁盘配置并得到每个配置项相对默认值是否开启;
 * 记录解析失败的配置项 (按默认关闭); 保存启动快照供界面判断"重启生效".</p>
 */
public final class LaunchConfig {

    private static final Path CONFIG_FILE = Path.of("config", "easytweak.yaml");
    private static final String MIXIN_ROOT = "com.dearxuan.easytweak.mixin.";

    private record Entry(Field field, Class<?> type, Object defaultValue, EasyConfig annotation) {
    }

    /** 解析结果: 值、是否相对默认值开启、是否解析失败. */
    private record Parsed(Map<String, Object> values, Map<String, Boolean> enabled, Set<String> invalid) {
    }

    /** 全限定字段名 -> 元数据, 在首次访问时构建. */
    private static final Map<String, Entry> ENTRIES = new LinkedHashMap<>();

    private static ModConfig startupConfig;
    private static Set<String> startupPackages = Set.of();
    private static Set<String> startupInvalid = Set.of();
    private static Parsed startupParsed;

    /** isDirty 的 mtime 缓存: 文件未变化时直接返回上次判定, 避免界面每帧读盘解析. */
    private static long dirtyCacheMtime = Long.MIN_VALUE;
    private static boolean dirtyCacheResult;

    static {
        try {
            indexEntries(new ModConfig());
        } catch (Exception e) {
            warn("Failed to index config entries: " + e);
        }
    }

    private static void indexEntries(ModConfig defaults) {
        for (Field category : ModConfig.class.getDeclaredFields()) {
            if (Modifier.isStatic(category.getModifiers()) || Modifier.isPrivate(category.getModifiers())
                    || category.getType().isPrimitive()) {
                continue;
            }
            Object categoryValue;
            try {
                categoryValue = category.get(defaults);
            } catch (IllegalAccessException e) {
                continue;
            }
            for (Field field : category.getType().getDeclaredFields()) {
                EasyConfig annotation = field.getAnnotation(EasyConfig.class);
                if (annotation == null || Modifier.isStatic(field.getModifiers())
                        || Modifier.isPrivate(field.getModifiers())) {
                    continue;
                }
                try {
                    ENTRIES.put(category.getName() + "." + field.getName(),
                            new Entry(field, field.getType(), field.get(categoryValue), annotation));
                } catch (IllegalAccessException ignored) {
                }
            }
        }
    }

    /** 初始化启动配置. 由 Mixin 配置插件在游戏启动早期调用, 幂等. */
    public static synchronized void initialize() {
        if (startupConfig != null) {
            return;
        }
        Parsed parsed = parseFromDisk(true);
        startupParsed = parsed;
        startupInvalid = parsed.invalid();

        ModConfig config = new ModConfig();
        applyParsed(config, parsed);
        startupConfig = config;

        Set<String> packages = new HashSet<>();
        for (Map.Entry<String, Boolean> flag : parsed.enabled().entrySet()) {
            if (!flag.getValue()) {
                continue;
            }
            Entry entry = ENTRIES.get(flag.getKey());
            if (entry != null) {
                Collections.addAll(packages, entry.annotation().mixinPackage());
            }
        }
        startupPackages = Set.copyOf(packages);
    }

    /** 返回启动时冻结的配置实例, 游戏运行期间保持不变. */
    public static ModConfig getStartupConfig() {
        initialize();
        return startupConfig;
    }

    /** 当前磁盘配置是否与启动配置不同 (需要重启才能生效). */
    public static synchronized boolean isDirty() {
        initialize();
        long mtime = configMtime();
        if (mtime == dirtyCacheMtime) {
            return dirtyCacheResult;
        }
        Parsed current = parseFromDisk(false);
        // enabled 由 values 派生, 无需单独比较; invalid 必须保留 (不同原始文本可解析为相同值但异常集合不同)
        dirtyCacheResult = !current.values().equals(startupParsed.values())
                || !current.invalid().equals(startupParsed.invalid());
        dirtyCacheMtime = mtime;
        return dirtyCacheResult;
    }

    private static long configMtime() {
        try {
            return Files.getLastModifiedTime(CONFIG_FILE).toMillis();
        } catch (IOException e) {
            return -1;
        }
    }

    /** 某个配置项在启动时是否解析失败. */
    public static boolean isInvalid(String fullKey) {
        initialize();
        return startupInvalid.contains(fullKey);
    }

    /** 当前启动配置中该 mixin 类是否应被注入. 插件只作用于本模组 mixins.json, 类名必以 MIXIN_ROOT 开头. */
    public static boolean shouldApplyMixin(String mixinClassName) {
        initialize();
        String relative = mixinClassName.substring(MIXIN_ROOT.length());
        for (String pkg : startupPackages) {
            if (relative.startsWith(pkg + ".")) {
                return true;
            }
        }
        return false;
    }

    /** 启动时解析失败的配置项全限定名集合. */
    public static Set<String> getInvalidKeys() {
        initialize();
        return startupInvalid;
    }

    private static void applyParsed(ModConfig config, Parsed parsed) {
        for (Map.Entry<String, Entry> item : ENTRIES.entrySet()) {
            Entry entry = item.getValue();
            Object value = parsed.values().getOrDefault(item.getKey(), entry.defaultValue());
            try {
                entry.field().setAccessible(true);
                entry.field().set(getOwner(config, item.getKey()), value);
            } catch (IllegalAccessException | NoSuchFieldException ignored) {
            }
        }
    }

    private static Object getOwner(ModConfig config, String fullKey) throws NoSuchFieldException {
        String categoryName = fullKey.substring(0, fullKey.indexOf('.'));
        Field category = ModConfig.class.getDeclaredField(categoryName);
        category.setAccessible(true);
        try {
            return category.get(config);
        } catch (IllegalAccessException e) {
            throw new NoSuchFieldException(categoryName);
        }
    }

    /** 从磁盘读取并返回可编辑的 ModConfig 实例 (解析失败项使用默认值). */
    public static ModConfig loadEditable() {
        ModConfig config = new ModConfig();
        applyParsed(config, parseFromDisk(false));
        return config;
    }

    /**
     * 手写解析 config/easytweak.yaml. 仅识别"分类: + 缩进配置项: 值"两级结构.
     * 无法识别或类型不匹配的行会被跳过并打印警告, 对应项使用默认值.
     */
    private static Parsed parseFromDisk(boolean logWarnings) {
        Map<String, String> raw = new LinkedHashMap<>();
        if (Files.exists(CONFIG_FILE)) {
            String category = null;
            try {
                for (String source : Files.readAllLines(CONFIG_FILE, StandardCharsets.UTF_8)) {
                    String line = stripComment(source);
                    if (line.isBlank()) {
                        continue;
                    }
                    int indent = line.length() - line.stripLeading().length();
                    String content = line.strip();
                    if (indent == 0 && content.endsWith(":")) {
                        category = content.substring(0, content.length() - 1).strip();
                    } else if (indent > 0 && category != null) {
                        int colon = content.indexOf(':');
                        if (colon > 0) {
                            raw.put(category + "." + content.substring(0, colon).strip(),
                                    content.substring(colon + 1).strip());
                        }
                    }
                }
            } catch (IOException e) {
                warn("Failed to read config file: " + e);
            }
        }

        Map<String, Object> values = new HashMap<>();
        Map<String, Boolean> enabled = new HashMap<>();
        Set<String> invalid = new HashSet<>();
        List<String> warnings = new ArrayList<>();

        for (Map.Entry<String, Entry> item : ENTRIES.entrySet()) {
            String key = item.getKey();
            Entry entry = item.getValue();
            Object defaultValue = entry.defaultValue();
            String text = raw.get(key);

            if (text == null) {
                values.put(key, defaultValue);
                enabled.put(key, false);
                continue;
            }

            Object parsed = parseValue(text, entry.type(), key, entry.annotation(), warnings);
            if (parsed == UNPARSEABLE) {
                invalid.add(key);
                parsed = defaultValue;
            }
            values.put(key, parsed);
            enabled.put(key, !parsed.equals(defaultValue));
        }

        for (String key : raw.keySet()) {
            if (!ENTRIES.containsKey(key)) {
                warnings.add("Unknown config entry '" + key + "'");
            }
        }
        if (logWarnings && !warnings.isEmpty()) {
            warn("Config parsing issues (" + warnings.size() + "), affected entries use defaults:");
            for (String warning : warnings) {
                warn("  - " + warning);
            }
        }

        return new Parsed(Map.copyOf(values), Map.copyOf(enabled), Set.copyOf(invalid));
    }

    private static final Object UNPARSEABLE = new Object();

    private static Object parseValue(String text, Class<?> type, String key, EasyConfig annotation, List<String> warnings) {
        try {
            if (type == boolean.class || type == Boolean.class) {
                if (text.equalsIgnoreCase("true")) {
                    return Boolean.TRUE;
                }
                if (text.equalsIgnoreCase("false")) {
                    return Boolean.FALSE;
                }
                warnings.add(key + " = '" + text + "' is not a boolean");
                return UNPARSEABLE;
            }
            if (type == int.class || type == Integer.class) {
                int value = Integer.parseInt(text);
                Value range = annotation.value();
                if (range.defined()) {
                    value = Math.max(range.min(), Math.min(range.max(), value));
                }
                return value;
            }
        } catch (NumberFormatException e) {
            warnings.add(key + " = '" + text + "' is not an integer");
        }
        return UNPARSEABLE;
    }

    private static String stripComment(String line) {
        int hash = line.indexOf('#');
        return hash < 0 ? line : line.substring(0, hash);
    }

    private static void warn(String message) {
        System.err.println("[EasyTweak] [WARN] " + message);
    }

    private LaunchConfig() {
    }
}
