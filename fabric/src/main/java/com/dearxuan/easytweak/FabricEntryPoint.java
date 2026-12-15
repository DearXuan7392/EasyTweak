package com.dearxuan.easytweak;

import com.dearxuan.easytweak.config.ConfigManager;
import net.fabricmc.api.ModInitializer;

public class FabricEntryPoint implements ModInitializer {

    @Override
    public void onInitialize() {
        // 提前加载配置, 确保依赖配置的功能生效
        ConfigManager.get();
        com.dearxuan.easytweak.FabricEventHandler.register();
    }
}
