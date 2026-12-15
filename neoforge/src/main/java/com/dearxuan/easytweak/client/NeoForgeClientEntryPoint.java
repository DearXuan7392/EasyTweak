package com.dearxuan.easytweak.client;

import com.dearxuan.easytweak.Constants;
import com.dearxuan.easytweak.client.gui.EasyTweakConfigScreen;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.ModList;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.fml.event.lifecycle.FMLClientSetupEvent;
import net.neoforged.neoforge.client.gui.IConfigScreenFactory;

/**
 * NeoForge 客户端专属入口, 仅在物理客户端加载.
 * 注册客户端 GUI.
 */
@EventBusSubscriber(modid = Constants.MOD_ID, value = Dist.CLIENT)
public class NeoForgeClientEntryPoint {

    @SubscribeEvent
    public static void onClientSetup(FMLClientSetupEvent event) {
        ModList.get().getModContainerById(Constants.MOD_ID).ifPresent(container -> {
            container.registerExtensionPoint(
                    IConfigScreenFactory.class,
                    (modContainer, parentScreen) -> new EasyTweakConfigScreen(parentScreen)
            );
        });
    }
}
