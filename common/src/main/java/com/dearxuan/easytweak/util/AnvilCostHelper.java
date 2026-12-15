package com.dearxuan.easytweak.util;

/**
 * 铁砧花费上限的共用逻辑, 供双端各自的 AnvilMenu Mixin 调用.
 */
public class AnvilCostHelper {

    public static final int MAX_COST = 39;

    public static long capLevelCost(long original) {
        return Math.min(original, MAX_COST);
    }

    public static int capRepairCost(int original) {
        return Math.min(original, MAX_COST);
    }

    private AnvilCostHelper() {
    }
}
