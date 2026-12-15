package com.dearxuan.easytweak;

import com.dearxuan.easytweak.config.ConfigManager;
import com.dearxuan.easytweak.Constants;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.fml.event.lifecycle.FMLCommonSetupEvent;

@EventBusSubscriber(modid = Constants.MOD_ID)
public class NeoForgeEntryPoint {

    @SubscribeEvent
    public static void onCommonSetup(FMLCommonSetupEvent event) {
        // 提前加载配置, 确保依赖配置的功能生效
        ConfigManager.get();
    }
}
