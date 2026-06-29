/*
 * Copyright (c) 2025 The ZMK Contributors
 * SPDX-License-Identifier: MIT
 */

#include <zephyr/kernel.h>
#include <zephyr/device.h>
#include <zephyr/drivers/i2s.h>
#include <zephyr/logging/log.h>

LOG_MODULE_REGISTER(zmk_aux_port, CONFIG_ZMK_LOG_LEVEL);

#define I2S_NODE DT_NODELABEL(i2s0)

static int aux_port_init(void) {
    const struct device *i2s_dev = DEVICE_DT_GET(I2S_NODE);

    if (!device_is_ready(i2s_dev)) {
        LOG_ERR("I2S device not ready");
        return -ENODEV;
    }

    LOG_INF("kbaux: I2S device ready");
    return 0;
}

SYS_INIT(aux_port_init, APPLICATION, CONFIG_APPLICATION_INIT_PRIORITY);
