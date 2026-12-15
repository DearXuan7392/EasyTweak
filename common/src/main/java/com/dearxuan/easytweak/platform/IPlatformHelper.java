package com.dearxuan.easytweak.platform;

public interface IPlatformHelper {

    /**
     * 获取当前平台的名称.
     */
    String getPlatformName();

    /**
     * 检查具有给定 ID 的模组是否已加载.
     */
    boolean isModLoaded(String modId);

    /**
     * 检查游戏当前是否处于开发环境.
     */
    boolean isDevelopmentEnvironment();

    /**
     * 获取本模组的版本号 (从平台加载器的模组元数据读取).
     */
    String getModVersion();

    default String getEnvironmentName() {
        return isDevelopmentEnvironment() ? "development" : "production";
    }
}
