package com.dearxuan.easytweak.client.gui;

import com.dearxuan.easytweak.config.ConfigManager;
import com.dearxuan.easytweak.config.ModConfig;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;

import java.lang.reflect.Field;
import java.util.ArrayList;
import java.util.List;

/**
 * EasyTweak 原生配置界面主页: 分类选择列表.
 */
public class EasyTweakConfigScreen extends Screen {

    private static final int WIDGET_HEIGHT = 20;

    private final Screen parent;
    private final List<Field> categories = new ArrayList<>();

    private int contentWidth;
    private int left;
    private int right;

    public EasyTweakConfigScreen(Screen parent) {
        super(Component.translatable("easytweak.title"));
        this.parent = parent;
    }

    @Override
    protected void init() {
        categories.clear();
        for (Field field : ModConfig.class.getDeclaredFields()) {
            if (!java.lang.reflect.Modifier.isStatic(field.getModifiers())
                    && !java.lang.reflect.Modifier.isPrivate(field.getModifiers())
                    && !field.getType().isPrimitive()) {
                categories.add(field);
            }
        }

        contentWidth = Math.min(300, this.width - 20);
        left = this.width / 2 - contentWidth / 2;
        right = this.width / 2 + contentWidth / 2;

        int buttonHeight = 20;
        int gap = 2;
        int noticeY = 26;
        int listTop = 40;

        Button cancelButton = Button.builder(Component.translatable("easytweak.gui.cancel"), button -> this.onClose())
                .bounds(this.width / 2 - 100, this.height - 26, 200, WIDGET_HEIGHT)
                .build();
        addRenderableWidget(cancelButton);
        int bottomLimit = this.height - 32;

        int y = listTop;
        for (Field field : categories) {
            if (y + buttonHeight > bottomLimit) {
                break;
            }
            Component label = Component.translatable("easytweak." + field.getName());
            addRenderableWidget(Button.builder(label, button -> {
                        try {
                            this.minecraft.setScreen(new ConfigCategoryScreen(this, field));
                        } catch (IllegalAccessException e) {
                            com.dearxuan.easytweak.Constants.LOG.error("Failed to open config category", e);
                        }
                    })
                    .bounds(left, y, contentWidth, buttonHeight)
                    .build());
            y += buttonHeight + gap;
        }
    }

    @Override
    public void extractRenderState(GuiGraphicsExtractor graphics, int mouseX, int mouseY, float a) {
        super.extractRenderState(graphics, mouseX, mouseY, a);
        graphics.centeredText(this.font, this.title, this.width / 2, 12, -1);
        if (ConfigManager.isDirty()) {
            Component warning = Component.translatable("easytweak.gui.restart_required");
            graphics.text(this.font, warning.getString(),
                    (this.width - this.font.width(warning)) / 2, 26, 0xFFFF5555);
        } else {
            graphics.text(this.font,
                    Component.translatable("easytweak.gui.notice.local").getString(),
                    left, 26, -1);
        }
    }

    @Override
    public void onClose() {
        if (this.minecraft != null && parent != null) {
            this.minecraft.setScreen(parent);
        } else {
            super.onClose();
        }
    }
}
