/*
 * Copyright (c) 2025 The ZMK Contributors
 * SPDX-License-Identifier: MIT
 */

#include <zephyr/kernel.h>
#include <zephyr/device.h>
#include <zephyr/init.h>
#include <zephyr/logging/log.h>
#include <zephyr/net_buf.h>
#include <zephyr/usb/usb_device.h>
#include <zephyr/usb/class/usb_audio.h>

#include <zmk/aux_port.h>

LOG_MODULE_REGISTER(zmk_usb_audio, CONFIG_ZMK_LOG_LEVEL);

/* Fixed by the usb-audio-hp DT node: 48 kHz / 16-bit / stereo. */
#define USB_AUDIO_SR_HZ 48000U
#define USB_AUDIO_CH    2U

static const struct device *const hp_dev = DEVICE_DT_GET_ONE(usb_audio_hp);

/*
 * Host sent an audio OUT packet (USB device stack context). Push it straight
 * into the aux port, which owns all buffering and pacing — no aggregation or
 * hand-off thread needed here. We must free the buffer.
 */
static void data_received(const struct device *dev, struct net_buf *buffer,
                          size_t size)
{
    ARG_UNUSED(dev);

    if (buffer == NULL) {
        return;
    }

    if (size >= sizeof(int16_t)) {
        aux_port_push(ZMK_AUX_SRC_USB, USB_AUDIO_SR_HZ, USB_AUDIO_CH,
                      (const int16_t *)buffer->data, size / sizeof(int16_t));
    }

    net_buf_unref(buffer);
}

static void feature_update(const struct device *dev,
                           const struct usb_audio_fu_evt *evt)
{
    ARG_UNUSED(dev);

    switch (evt->cs) {
    case USB_AUDIO_FU_MUTE_CONTROL:
        LOG_INF("USB audio mute updated (ch %d)", evt->channel);
        break;
    case USB_AUDIO_FU_VOLUME_CONTROL:
        LOG_INF("USB audio volume updated (ch %d)", evt->channel);
        break;
    default:
        break;
    }
}

static const struct usb_audio_ops hp_ops = {
    .data_received_cb  = data_received,
    .feature_update_cb = feature_update,
};

static int usb_audio_init(void)
{
    if (!device_is_ready(hp_dev)) {
        LOG_ERR("USB audio device not ready");
        return -ENODEV;
    }

    usb_audio_register(hp_dev, &hp_ops);
    LOG_INF("USB audio speaker registered (48 kHz, 16-bit, stereo)");
    return 0;
}

SYS_INIT(usb_audio_init, APPLICATION, CONFIG_ZMK_AUX_USB_AUDIO_INIT_PRIORITY);
