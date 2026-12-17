package com.dearxuan.easytweak.mixin;

import com.dearxuan.easytweak.config.LaunchConfig;
import org.objectweb.asm.tree.ClassNode;
import org.spongepowered.asm.mixin.extensibility.IMixinConfigPlugin;
import org.spongepowered.asm.mixin.extensibility.IMixinInfo;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardOpenOption;
import java.util.List;
import java.util.Set;

/**
 * Mixin 注入过滤器. 根据启动期配置快照, 仅注入被开启功能所属的 mixin 包.
 * 该插件在 Mixin 初始化早期加载, 只依赖纯 JDK 的 {@link LaunchConfig}.
 */
public class MixinConfigPlugin implements IMixinConfigPlugin {

    /** 由 Gradle dev-run 注入 -Deasytweak.audit=true 时开启注入审计, release 环境无此属性. */
    private static final String AUDIT_PROPERTY = "easytweak.audit";

    private boolean audit = false;
    private Path auditFile;

    @Override
    public void onLoad(String mixinPackage) {
        LaunchConfig.initialize();
        audit = Boolean.getBoolean(AUDIT_PROPERTY);
        if (audit) {
            String port = System.getenv("MCTEST_PORT");
            String suffix = (port == null || port.isEmpty()) ? "default" : port;
            auditFile = Path.of("config", "easytweak.mixin-audit-" + suffix + ".log");
        }
    }

    @Override
    public String getRefMapperConfig() {
        return null;
    }

    @Override
    public boolean shouldApplyMixin(String targetClassName, String mixinClassName) {
        boolean apply = LaunchConfig.shouldApplyMixin(mixinClassName);
        if (audit) {
            try {
                Files.writeString(auditFile, (apply ? "APPLY " : "SKIP ") + mixinClassName + "\n",
                        StandardCharsets.UTF_8, StandardOpenOption.CREATE, StandardOpenOption.APPEND);
            } catch (IOException ignored) {
            }
        }
        return apply;
    }

    @Override
    public void acceptTargets(Set<String> myTargets, Set<String> otherTargets) {
    }

    @Override
    public List<String> getMixins() {
        return null;
    }

    @Override
    public void preApply(String targetClassName, ClassNode targetClass, String mixinClassName, IMixinInfo mixinInfo) {
    }

    @Override
    public void postApply(String targetClassName, ClassNode targetClass, String mixinClassName, IMixinInfo mixinInfo) {
    }
}
