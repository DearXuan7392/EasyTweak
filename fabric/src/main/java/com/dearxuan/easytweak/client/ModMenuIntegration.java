package com.dearxuan.easytweak.client;

import com.dearxuan.easytweak.client.gui.EasyTweakConfigScreen;
import com.terraformersmc.modmenu.api.ConfigScreenFactory;
import com.terraformersmc.modmenu.api.ModMenuApi;

public class ModMenuIntegration implements ModMenuApi {
    @Override
    public ConfigScreenFactory<?> getModConfigScreenFactory() {
        return EasyTweakConfigScreen::new;
    }
}
