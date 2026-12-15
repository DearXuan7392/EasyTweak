package com.dearxuan.easytweak.config.retention;

import java.lang.annotation.Retention;
import java.lang.annotation.RetentionPolicy;

@Retention(RetentionPolicy.RUNTIME)
public @interface Value {
    boolean defined() default false;

    int min() default 0;

    int max() default 255;
}
