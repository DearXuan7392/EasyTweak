package com.dearxuan.easytweak.client.gui;

import com.dearxuan.easytweak.config.ConfigManager;
import com.dearxuan.easytweak.config.ModConfig;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.components.AbstractWidget;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.input.MouseButtonEvent;
import net.minecraft.network.chat.Component;

import java.lang.reflect.Field;
import java.util.ArrayList;
import java.util.List;

/**
 * EasyTweak 原生配置界面主页: 分类选择列表.
 * 分类超出可视区时出现滚动条 (滚轮 / 拖拽), 矮窗口下全部分类仍可访问.
 */
public class EasyTweakConfigScreen extends Screen {

    private static final int WIDGET_HEIGHT = 20;
    private static final int BUTTON_HEIGHT = 20;
    private static final int GAP = 2;
    private static final int LIST_TOP = 40;

    private final Screen parent;
    private final List<Field> categories = new ArrayList<>();
    private final List<ScrollEntry> scrollWidgets = new ArrayList<>();

    private int contentWidth;
    private int left;
    private int right;
    private int viewBottom;
    private int contentHeight;
    private int maxScroll;
    private double scrollAmount;
    private boolean draggingThumb;

    private record ScrollEntry(AbstractWidget widget, int baseY) {
    }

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
        viewBottom = this.height - 32;

        scrollWidgets.clear();

        Button cancelButton = Button.builder(Component.translatable("easytweak.gui.cancel"), button -> this.onClose())
                .bounds(this.width / 2 - 100, this.height - 26, 200, WIDGET_HEIGHT)
                .build();
        addRenderableWidget(cancelButton);

        int y = LIST_TOP;
        for (Field field : categories) {
            Component label = Component.translatable("easytweak." + field.getName());
            Button button = Button.builder(label, b -> {
                        try {
                            this.minecraft.setScreen(new ConfigCategoryScreen(this, field));
                        } catch (IllegalAccessException e) {
                            com.dearxuan.easytweak.Constants.LOG.error("Failed to open config category", e);
                        }
                    })
                    .bounds(left, y, contentWidth, BUTTON_HEIGHT)
                    .build();
            scrollWidgets.add(new ScrollEntry(button, y));
            addWidget(button);
            y += BUTTON_HEIGHT + GAP;
        }
        contentHeight = Math.max(0, y - GAP - LIST_TOP);
        maxScroll = Math.max(0, contentHeight - (viewBottom - LIST_TOP));
        clampScroll();
        applyScroll();
    }

    private void clampScroll() {
        scrollAmount = Math.clamp(scrollAmount, 0, maxScroll);
    }

    private void applyScroll() {
        int offset = (int) Math.round(scrollAmount);
        for (ScrollEntry entry : scrollWidgets) {
            int y = entry.baseY() - offset;
            entry.widget().setY(y);
            entry.widget().visible = y + entry.widget().getHeight() > LIST_TOP && y < viewBottom;
        }
    }

    @Override
    public boolean mouseScrolled(double x, double y, double scrollX, double scrollY) {
        if (maxScroll > 0 && y >= LIST_TOP && y <= viewBottom) {
            scrollAmount -= scrollY * WIDGET_HEIGHT;
            clampScroll();
            applyScroll();
            return true;
        }
        return super.mouseScrolled(x, y, scrollX, scrollY);
    }

    @Override
    public boolean mouseClicked(MouseButtonEvent event, boolean doubleClick) {
        if (maxScroll > 0 && event.x() >= right + 4 && event.x() <= right + 10
                && event.y() >= LIST_TOP && event.y() <= viewBottom) {
            draggingThumb = true;
            scrollThumbTo(event.y());
            return true;
        }
        return super.mouseClicked(event, doubleClick);
    }

    @Override
    public boolean mouseDragged(MouseButtonEvent event, double dx, double dy) {
        if (draggingThumb) {
            scrollThumbTo(event.y());
            return true;
        }
        return super.mouseDragged(event, dx, dy);
    }

    @Override
    public boolean mouseReleased(MouseButtonEvent event) {
        draggingThumb = false;
        return super.mouseReleased(event);
    }

    private void scrollThumbTo(double y) {
        double fraction = (y - LIST_TOP) / (double) (viewBottom - LIST_TOP);
        scrollAmount = fraction * maxScroll;
        clampScroll();
        applyScroll();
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

        graphics.enableScissor(0, LIST_TOP, this.width, viewBottom);
        for (ScrollEntry entry : scrollWidgets) {
            if (entry.widget().visible) {
                entry.widget().extractRenderState(graphics, mouseX, mouseY, a);
            }
        }
        graphics.disableScissor();
        drawScrollbar(graphics);
    }

    private void drawScrollbar(GuiGraphicsExtractor graphics) {
        if (maxScroll <= 0) {
            return;
        }
        int trackX = right + 4;
        graphics.fill(trackX, LIST_TOP, trackX + 6, viewBottom, 0xFF151515);
        int viewHeight = viewBottom - LIST_TOP;
        int thumbHeight = Math.max(16, viewHeight * viewHeight / contentHeight);
        double fraction = scrollAmount / maxScroll;
        int thumbY = LIST_TOP + (int) ((viewHeight - thumbHeight) * fraction);
        graphics.fill(trackX, thumbY, trackX + 6, thumbY + thumbHeight, draggingThumb ? 0xFFAAAAAA : 0xFF7A7A7A);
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