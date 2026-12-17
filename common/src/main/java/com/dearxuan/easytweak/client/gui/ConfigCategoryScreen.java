package com.dearxuan.easytweak.client.gui;

import com.dearxuan.easytweak.config.ConfigManager;
import com.dearxuan.easytweak.config.ModConfig;
import com.dearxuan.easytweak.config.retention.EasyConfig;
import com.dearxuan.easytweak.config.retention.Value;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.components.AbstractWidget;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.components.CycleButton;
import net.minecraft.client.gui.components.EditBox;
import net.minecraft.client.gui.components.Tooltip;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.input.MouseButtonEvent;
import net.minecraft.network.chat.CommonComponents;
import net.minecraft.network.chat.Component;

import java.lang.reflect.Field;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;

/**
 * 单个分类的配置界面: 描述在左, 开关按钮或数值输入框在右.
 * 控件值相对打开界面时的快照被修改则文字变绿; 无效输入标红并禁止保存.
 * 启动期解析失败的配置项显示红色"异常", 必须点击该项恢复默认后才能保存.
 * 页面内容超出可视区时自动出现滚动条.
 */
public class ConfigCategoryScreen extends Screen {

    private static final int WIDGET_HEIGHT = 20;
    private static final int ROW_ADVANCE = 30;
    private static final int LABEL_HEIGHT = 9;
    private static final int CONTROL_WIDTH = 120;
    private static final int ABNORMAL_WIDTH = 34;

    private static final int MODIFIED_COLOR = 0xFF55FF55;
    private static final int INVALID_COLOR = 0xFFFF5555;
    private static final int ABNORMAL_COLOR = 0xFFFF5555;

    private final Screen parent;
    private final Field categoryField;
    private final ModConfig editable;
    private final Object category;
    private final Map<String, Object> snapshot = new HashMap<>();
    /** 启动期解析失败、但尚未在本界面单独恢复默认的配置项. */
    private final Set<String> pendingAbnormal = new HashSet<>();

    private int contentWidth;
    private int left;
    private int right;
    private int viewTop;
    private int viewBottom;
    private int contentHeight;
    private int maxScroll;
    private double scrollAmount;
    private boolean draggingThumb;

    private final List<ScrollEntry> scrollWidgets = new ArrayList<>();
    private final List<RowLabel> rowLabels = new ArrayList<>();
    private final List<AbnormalMark> abnormalMarks = new ArrayList<>();
    private final List<IntRow> intRows = new ArrayList<>();
    private final List<BoolRow> boolRows = new ArrayList<>();

    private Button saveButton;

    private record ScrollEntry(AbstractWidget widget, int baseY) {
    }

    private record RowLabel(Component text, int baseY) {
    }

    private record AbnormalMark(Field field, String fullKey, int baseY) {
    }

    private record IntRow(Field field, EditBox box, int min, int max, int original, int baseY) {
    }

    private record BoolRow(Field field, CycleButton<Boolean> button) {
    }

    public ConfigCategoryScreen(Screen parent, Field categoryField) throws IllegalAccessException {
        super(Component.translatable("easytweak." + categoryField.getName()));
        this.parent = parent;
        this.categoryField = categoryField;
        this.editable = ConfigManager.loadEditable();
        this.category = categoryField.get(this.editable);
        buildSnapshot();
    }

    @Override
    protected void init() {
        contentWidth = Math.min(300, this.width - 20);
        left = this.width / 2 - contentWidth / 2;
        right = this.width / 2 + contentWidth / 2;

        int buttonsY = this.height - 26;
        viewTop = ConfigManager.isDirty() ? 46 : 34;
        viewBottom = buttonsY - 10;

        scrollWidgets.clear();
        rowLabels.clear();
        abnormalMarks.clear();
        intRows.clear();
        boolRows.clear();
        saveButton = null;

        buildConfigList();

        maxScroll = Math.max(0, contentHeight - (viewBottom - viewTop));
        clampScroll();
        applyScroll();

        int third = (contentWidth - 8) / 3;

        Button cancelButton = Button.builder(Component.translatable("easytweak.gui.cancel"), button -> this.onClose())
                .bounds(left, buttonsY, third, WIDGET_HEIGHT).build();
        addRenderableWidget(cancelButton);

        Button resetButton = Button.builder(Component.translatable("easytweak.gui.reset_defaults"), button -> resetToDefaults())
                .bounds(left + third + 4, buttonsY, third, WIDGET_HEIGHT).build();
        addRenderableWidget(resetButton);

        saveButton = Button.builder(Component.translatable("easytweak.gui.save"), button -> applyAndSaveConfig())
                .bounds(right - third, buttonsY, third, WIDGET_HEIGHT).build();
        addRenderableWidget(saveButton);
    }

    /** 按注解反射生成配置行: 每个配置项一行 (描述在左, 开关或数值输入框在右). */
    private void buildConfigList() {
        int y = viewTop;
        Class<?> type = categoryField.getType();
        for (Field field : type.getDeclaredFields()) {
            if (!field.isAnnotationPresent(EasyConfig.class)) {
                continue;
            }
            field.setAccessible(true);
            EasyConfig easyConfig = field.getAnnotation(EasyConfig.class);

            String nameKey = "easytweak." + categoryField.getName() + "." + field.getName();
            String tooltipKey = easyConfig.tooltip().equals("<modid>.<name>.tooltip")
                    ? nameKey + ".tooltip" : easyConfig.tooltip();
            Component tooltip = Component.translatable(tooltipKey);

            rowLabels.add(new RowLabel(Component.translatable(nameKey), y + (WIDGET_HEIGHT - LABEL_HEIGHT) / 2 + 1));

            String fullKey = categoryField.getName() + "." + field.getName();
            if (ConfigManager.getInvalidKeys().contains(fullKey)) {
                pendingAbnormal.add(fullKey);
                abnormalMarks.add(new AbnormalMark(field, fullKey, y));
            }

            Class<?> fieldType = field.getType();
            if (fieldType == int.class || fieldType == Integer.class) {
                y = addIntRow(field, easyConfig, tooltip, y);
            } else if (fieldType == boolean.class || fieldType == Boolean.class) {
                y = addBoolRow(field, tooltip, y);
            }
        }
        contentHeight = y - viewTop;
    }

    private int addIntRow(Field field, EasyConfig easyConfig, Component tooltip, int y) {
        Value valueAnno = easyConfig.value();
        int min = valueAnno.defined() ? valueAnno.min() : Integer.MIN_VALUE;
        int max = valueAnno.defined() ? valueAnno.max() : Integer.MAX_VALUE;
        int original = getFieldValueInt(field, 0);

        EditBox box = new EditBox(this.font, right - CONTROL_WIDTH, y, CONTROL_WIDTH, WIDGET_HEIGHT,
                Component.translatable("easytweak." + categoryField.getName() + "." + field.getName()));
        box.setMaxLength(11);
        box.setValue(String.valueOf(original));
        box.setTooltip(Tooltip.create(tooltip));
        box.setResponder(value -> {
            String filtered = filterNumeric(value);
            if (!filtered.equals(value)) {
                box.setValue(filtered);
            }
        });
        addScrollable(box, y);
        intRows.add(new IntRow(field, box, min, max, original, y));
        return y + ROW_ADVANCE;
    }

    private int addBoolRow(Field field, Component tooltip, int y) {
        CycleButton<Boolean> button = CycleButton.builder(
                        value -> value ? CommonComponents.OPTION_ON : CommonComponents.OPTION_OFF,
                        getFieldValueBoolean(field, false))
                .withValues(List.of(true, false))
                .displayOnlyValue()
                .create(right - CONTROL_WIDTH, y, CONTROL_WIDTH, WIDGET_HEIGHT,
                        Component.translatable("easytweak." + categoryField.getName() + "." + field.getName()), (b, v) -> {
                        });
        button.setTooltip(Tooltip.create(tooltip));
        addScrollable(button, y);
        boolRows.add(new BoolRow(field, button));
        return y + ROW_ADVANCE;
    }

    private void addScrollable(AbstractWidget widget, int baseY) {
        scrollWidgets.add(new ScrollEntry(widget, baseY));
        addWidget(widget);
    }

    private void buildSnapshot() {
        snapshot.clear();
        for (Field field : categoryField.getType().getDeclaredFields()) {
            if (!field.isAnnotationPresent(EasyConfig.class)) {
                continue;
            }
            field.setAccessible(true);
            try {
                snapshot.put(field.getName(), field.get(category));
            } catch (Exception ignored) {
            }
        }
    }

    /** 保存当前控件值并关闭界面. */
    private void applyAndSaveConfig() {
        if (!pendingAbnormal.isEmpty()) {
            return;
        }
        saveConfigFromFields();
        ConfigManager.save(this.editable);
        this.onClose();
    }

    /** 从控件读取值写回配置: 数值非法则恢复打开时的值, 超出范围则收紧到边界. */
    private void saveConfigFromFields() {
        for (IntRow row : intRows) {
            setFieldValue(row.field(), Math.clamp(parseRowValue(row), row.min(), row.max()));
        }
        for (BoolRow row : boolRows) {
            setFieldValue(row.field(), row.button().getValue());
        }
    }

    private static int parseRowValue(IntRow row) {
        try {
            return Integer.parseInt(row.box().getValue());
        } catch (NumberFormatException e) {
            return row.original();
        }
    }

    private static boolean isRowInvalid(IntRow row) {
        try {
            int value = Integer.parseInt(row.box().getValue());
            return value < row.min() || value > row.max();
        } catch (NumberFormatException e) {
            return true;
        }
    }

    private static String filterNumeric(String value) {
        StringBuilder result = new StringBuilder(value.length());
        for (int i = 0; i < value.length(); i++) {
            char c = value.charAt(i);
            if (c >= '0' && c <= '9' || c == '-' && result.isEmpty()) {
                result.append(c);
            }
        }
        return result.toString();
    }

    /** 全部恢复默认: 将控件的值重置为默认值 (仅写入缓冲, 点击保存后才生效). */
    private void resetToDefaults() {
        Object defaults;
        try {
            defaults = categoryField.getType().getDeclaredConstructor().newInstance();
        } catch (Exception e) {
            return;
        }
        for (IntRow row : intRows) {
            row.box().setValue(String.valueOf(getFieldValue(defaults, row.field(), 0)));
        }
        for (BoolRow row : boolRows) {
            Object defaultValue = getFieldValue(defaults, row.field(), false);
            if (defaultValue instanceof Boolean b) {
                row.button().setValue(b);
            }
        }
    }

    /** 将单个异常项恢复默认并清除其异常标记. */
    private void restoreAbnormal(AbnormalMark mark) {
        Object defaults;
        try {
            defaults = categoryField.getType().getDeclaredConstructor().newInstance();
        } catch (Exception e) {
            return;
        }
        Object defaultValue = getFieldValue(defaults, mark.field(), null);
        for (IntRow row : intRows) {
            if (row.field() == mark.field()) {
                int intDefault = defaultValue instanceof Integer i ? i : 0;
                row.box().setValue(String.valueOf(intDefault));
                break;
            }
        }
        for (BoolRow row : boolRows) {
            if (row.field() == mark.field()) {
                row.button().setValue(defaultValue instanceof Boolean b ? b : false);
                break;
            }
        }
        pendingAbnormal.remove(mark.fullKey());
    }

    @Override
    public void tick() {
        super.tick();
        updateModifiedColors();
        if (saveButton != null) {
            saveButton.active = !hasInvalidRows() && pendingAbnormal.isEmpty();
        }
    }

    private boolean hasInvalidRows() {
        for (IntRow row : intRows) {
            if (isRowInvalid(row)) {
                return true;
            }
        }
        return false;
    }

    private void updateModifiedColors() {
        for (IntRow row : intRows) {
            int color;
            if (isRowInvalid(row)) {
                color = INVALID_COLOR;
            } else {
                boolean modified = parseRowValue(row) != intSnapshot(row.field());
                color = modified ? MODIFIED_COLOR : EditBox.DEFAULT_TEXT_COLOR;
            }
            row.box().setTextColor(color);
        }
        for (BoolRow row : boolRows) {
            boolean modified = row.button().getValue() != boolSnapshot(row.field());
            row.button().setMessage(colored(row.button().getValue()
                    ? CommonComponents.OPTION_ON : CommonComponents.OPTION_OFF, modified));
        }
    }

    private int intSnapshot(Field field) {
        Object value = snapshot.get(field.getName());
        return value instanceof Integer integer ? integer : 0;
    }

    private boolean boolSnapshot(Field field) {
        Object value = snapshot.get(field.getName());
        return value instanceof Boolean b && b;
    }

    private static Component colored(Component base, boolean dirty) {
        return dirty ? base.copy().withStyle(style -> style.withColor(MODIFIED_COLOR)) : base;
    }

    private void clampScroll() {
        scrollAmount = Math.clamp(scrollAmount, 0, maxScroll);
    }

    private void applyScroll() {
        int offset = (int) Math.round(scrollAmount);
        for (ScrollEntry entry : scrollWidgets) {
            int y = entry.baseY() - offset;
            entry.widget().setY(y);
            entry.widget().visible = y + entry.widget().getHeight() > viewTop && y < viewBottom;
        }
    }

    @Override
    public boolean mouseScrolled(double x, double y, double scrollX, double scrollY) {
        if (maxScroll > 0 && y >= viewTop && y <= viewBottom) {
            scrollAmount -= scrollY * WIDGET_HEIGHT;
            clampScroll();
            applyScroll();
            return true;
        }
        return super.mouseScrolled(x, y, scrollX, scrollY);
    }

    @Override
    public boolean mouseClicked(MouseButtonEvent event, boolean doubleClick) {
        int offset = (int) Math.round(scrollAmount);
        for (AbnormalMark mark : abnormalMarks) {
            if (!pendingAbnormal.contains(mark.fullKey())) {
                continue;
            }
            int y = mark.baseY() - offset;
            int x = right - CONTROL_WIDTH - ABNORMAL_WIDTH - 4;
            if (event.x() >= x && event.x() <= x + ABNORMAL_WIDTH && event.y() >= y && event.y() <= y + WIDGET_HEIGHT) {
                restoreAbnormal(mark);
                return true;
            }
        }
        if (maxScroll > 0 && event.x() >= right + 4 && event.x() <= right + 10
                && event.y() >= viewTop && event.y() <= viewBottom) {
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
        double fraction = (y - viewTop) / (double) (viewBottom - viewTop);
        scrollAmount = fraction * maxScroll;
        clampScroll();
        applyScroll();
    }

    @Override
    public void extractRenderState(GuiGraphicsExtractor graphics, int mouseX, int mouseY, float a) {
        super.extractRenderState(graphics, mouseX, mouseY, a);

        graphics.enableScissor(0, viewTop, this.width, viewBottom);
        int offset = (int) Math.round(scrollAmount);
        for (RowLabel label : rowLabels) {
            int y = label.baseY() - offset;
            if (y + LABEL_HEIGHT > viewTop && y < viewBottom) {
                graphics.text(this.font, clipText(label.text().getString()), left, y, -1);
            }
        }
        for (ScrollEntry entry : scrollWidgets) {
            if (entry.widget().visible) {
                entry.widget().extractRenderState(graphics, mouseX, mouseY, a);
            }
        }
        for (AbnormalMark mark : abnormalMarks) {
            if (!pendingAbnormal.contains(mark.fullKey())) {
                continue;
            }
            int y = mark.baseY() - offset;
            if (y + LABEL_HEIGHT > viewTop && y < viewBottom) {
                int x = right - CONTROL_WIDTH - ABNORMAL_WIDTH - 4;
                graphics.text(this.font, clipText(Component.translatable("easytweak.gui.abnormal").getString()),
                        x, y + (WIDGET_HEIGHT - LABEL_HEIGHT) / 2 + 1, ABNORMAL_COLOR);
            }
        }
        for (IntRow row : intRows) {
            if (row.box().visible && isRowInvalid(row)) {
                int y = row.baseY() - offset + WIDGET_HEIGHT + 1;
                if (y + LABEL_HEIGHT > viewTop && y < viewBottom) {
                    Component warning = Component.translatable("easytweak.gui.invalid_value", row.min(), row.max());
                    graphics.text(this.font, clipText(warning.getString()), right - CONTROL_WIDTH, y, INVALID_COLOR);
                }
            }
        }
        graphics.disableScissor();

        graphics.centeredText(this.font, this.title, this.width / 2, 12, -1);
        if (ConfigManager.isDirty()) {
            drawRestartWarning(graphics);
        }
        drawScrollbar(graphics);
    }

    private void drawRestartWarning(GuiGraphicsExtractor graphics) {
        Component warning = Component.translatable("easytweak.gui.restart_required");
        int x = (this.width - this.font.width(warning)) / 2;
        graphics.text(this.font, warning.getString(), x, 24, ABNORMAL_COLOR);
    }

    private String clipText(String text) {
        if (this.font.width(text) <= contentWidth) {
            return text;
        }
        return this.font.plainSubstrByWidth(text, contentWidth - 8) + "...";
    }

    private void drawScrollbar(GuiGraphicsExtractor graphics) {
        if (maxScroll <= 0) {
            return;
        }
        int trackX = right + 4;
        graphics.fill(trackX, viewTop, trackX + 6, viewBottom, 0xFF151515);
        int viewHeight = viewBottom - viewTop;
        int thumbHeight = Math.max(16, viewHeight * viewHeight / contentHeight);
        double fraction = (double) scrollAmount / maxScroll;
        int thumbY = viewTop + (int) ((viewHeight - thumbHeight) * fraction);
        graphics.fill(trackX, thumbY, trackX + 6, thumbY + thumbHeight, draggingThumb ? 0xFFAAAAAA : 0xFF7A7A7A);
    }

    @Override
    protected void repositionElements() {
        saveConfigFromFields();
        super.repositionElements();
    }

    @Override
    public void onClose() {
        if (this.minecraft != null && parent != null) {
            this.minecraft.setScreen(parent);
        } else {
            super.onClose();
        }
    }

    private int getFieldValueInt(Field field, int defaultValue) {
        Object value = getFieldValue(category, field, defaultValue);
        return value instanceof Integer integer ? integer : defaultValue;
    }

    private boolean getFieldValueBoolean(Field field, boolean defaultValue) {
        Object value = getFieldValue(category, field, defaultValue);
        return value instanceof Boolean b && b;
    }

    private static Object getFieldValue(Object instance, Field field, Object defaultValue) {
        try {
            return field.get(instance);
        } catch (Exception e) {
            return defaultValue;
        }
    }

    private void setFieldValue(Field field, Object value) {
        try {
            field.set(category, value);
        } catch (Exception e) {
            com.dearxuan.easytweak.Constants.LOG.error("Failed to write config field " + field.getName(), e);
        }
    }
}
