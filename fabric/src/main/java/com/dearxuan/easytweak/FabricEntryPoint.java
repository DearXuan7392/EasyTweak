package com.dearxuan.easytweak;

import net.fabricmc.api.ModInitializer;

public class FabricEntryPoint implements ModInitializer {

    @Override
    public void onInitialize() {
        FabricEventHandler.register();
    }
}