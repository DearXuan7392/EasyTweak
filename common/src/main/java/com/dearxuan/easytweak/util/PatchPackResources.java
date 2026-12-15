package com.dearxuan.easytweak.util;

import com.dearxuan.easytweak.Constants;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.server.packs.PackLocationInfo;
import net.minecraft.server.packs.PackResources;
import net.minecraft.server.packs.PackType;
import net.minecraft.server.packs.metadata.MetadataSectionType;
import net.minecraft.server.packs.repository.PackSource;
import net.minecraft.server.packs.resources.IoSupplier;
import net.minecraft.resources.Identifier;
import org.jetbrains.annotations.Nullable;

import java.io.ByteArrayInputStream;
import java.io.InputStream;
import java.util.Optional;
import java.util.Set;

/**
 * 注册表补丁资源的虚拟资源包, 仅用于包装模组 Jar 内自带的补丁 JSON,
 * 不参与任何资源扫描与列表.
 */
public class PatchPackResources implements PackResources {

    public static final PatchPackResources INSTANCE = new PatchPackResources();

    private static final PackLocationInfo LOCATION = new PackLocationInfo(
            "easytweak_patches",
            Component.literal("EasyTweak").withStyle(ChatFormatting.GRAY),
            PackSource.BUILT_IN,
            Optional.empty()
    );

    private PatchPackResources() {
    }

    /**
     * 以类路径文件构造一个资源, 每次读取都返回全新的流.
     */
    @Nullable
    public static ResourceHolder readClasspathResource(String classpathPath) {
        try (InputStream stream = PatchPackResources.class.getResourceAsStream(classpathPath)) {
            if (stream == null) {
                return null;
            }
            byte[] bytes = stream.readAllBytes();
            return new ResourceHolder(bytes);
        } catch (Exception e) {
            Constants.LOG.error("Failed to read patch resource " + classpathPath, e);
            return null;
        }
    }

    @Nullable
    @Override
    public IoSupplier<InputStream> getResource(PackType type, Identifier location) {
        return null;
    }

    @Override
    public void listResources(PackType type, String namespace, String directory, ResourceOutput output) {
    }

    @Override
    public Set<String> getNamespaces(PackType type) {
        return Set.of();
    }

    @Override
    public PackLocationInfo location() {
        return LOCATION;
    }

    @Nullable
    @Override
    public IoSupplier<InputStream> getRootResource(String... path) {
        return null;
    }

    @Nullable
    @Override
    public <T> T getMetadataSection(MetadataSectionType<T> type) {
        return null;
    }

    @Override
    public void close() {
    }

    public record ResourceHolder(byte[] bytes) {
        public IoSupplier<InputStream> supplier() {
            return () -> new ByteArrayInputStream(bytes);
        }
    }
}
