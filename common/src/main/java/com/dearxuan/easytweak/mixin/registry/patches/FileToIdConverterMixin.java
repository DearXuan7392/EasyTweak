package com.dearxuan.easytweak.mixin.registry.patches;

import com.dearxuan.easytweak.util.RegistryPatches;
import net.minecraft.resources.FileToIdConverter;
import net.minecraft.resources.Identifier;
import net.minecraft.server.packs.resources.Resource;
import net.minecraft.server.packs.resources.ResourceManager;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

import java.util.Map;

/**
 * 数据包注册表加载补丁: 按配置向配方注册表注入自定义配方,
 * 并用补丁 JSON 覆盖原版附魔定义 (移除互斥 / 支持弩).
 *
 * <p>通过 {@link FileToIdConverter#listMatchingResources} 注入:
 * 该方法在注册表加载任务中以注册表目录名为前缀调用,
 * 前缀 "recipe" / "enchantment" 分别对应配方与附魔注册表.</p>
 */
@Mixin(FileToIdConverter.class)
public class FileToIdConverterMixin {

    @Inject(method = "listMatchingResources", at = @At("RETURN"), cancellable = true)
    private void easytweak$injectPatches(ResourceManager resourceManager,
                                         CallbackInfoReturnable<Map<Identifier, Resource>> cir) {
        FileToIdConverter self = (FileToIdConverter) (Object) this;
        switch (self.prefix()) {
            case "recipe" -> cir.setReturnValue(RegistryPatches.injectRecipes(cir.getReturnValue()));
            case "enchantment" -> cir.setReturnValue(RegistryPatches.overrideEnchantments(cir.getReturnValue()));
            default -> {
            }
        }
    }
}
