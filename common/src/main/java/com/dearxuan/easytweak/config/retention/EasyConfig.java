package com.dearxuan.easytweak.config.retention;

import java.lang.annotation.Retention;
import java.lang.annotation.RetentionPolicy;

@Retention(RetentionPolicy.RUNTIME)
public @interface EasyConfig {

    Value value() default @Value;

    String tooltip() default "<modid>.<name>.tooltip";

    /**
     * 该配置项控制的 mixin 功能包 (相对 com.dearxuan.easytweak.mixin).
     * 仅当该配置项相对默认值被开启时, 这些包内的 mixin 才会被注入.
     */
    String[] mixinPackage() default {};
}
