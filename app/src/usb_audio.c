/*
 * Copyright (c) 2025 The ZMK Contributors
 * SPDX-License-Identifier: MIT
 */

#include <zephyr/kernel.h>
#include <zephyr/device.h>
#include <zephyr/init.h>
#include <zephyr/logging/log.h>
#include <zephyr/net_buf.h>
#include <zephyr/sys/ring_buffer.h>
#include <zephyr/usb/usb_device.h>
#include <zephyr/usb/class/usb_audio.h>

#include <zmk/aux_port.h>

LOG_MODULE_REGISTER(zmk_usb_audio, CONFIG_ZMK_LOG_LEVEL);

/*
 * The USB Audio speaker is fixed at 48 kHz / 16-bit / stereo (see the
 * usb-audio-hp node in the board overlay).  USB delivers one isochronous
 * OUT packet every 1 ms (48 samples/channel); we aggregate them into 10 ms
 * frames to match the aux port I2S block sizing shared with the BT sink.
 */
#define SR_HZ          48000U
#define N_CH           2U
#define FRAME_US       10000U
#define SAMPLES_PER_CH (SR_HZ / 1000U * (FRAME_US / 1000U)) /* 480 */
#define FRAME_SAMPLES  (SAMPLES_PER_CH * N_CH)              /* 960 */
#define FRAME_BYTES    (FRAME_SAMPLES * sizeof(int16_t))    /* 1920 */

/* ~40 ms of elastic buffering to bridge the USB and I2S clock domains. */
#define RB_BYTES (FRAME_BYTES * 4U)

/* Tear the I2S stream down after this long with no USB audio packets. */
#define IDLE_STOP_MS 50

RING_BUF_DECLARE(usb_pcm_rb, RB_BYTES);
static K_SEM_DEFINE(pcm_sem, 0, 1);

static const struct device *const hp_dev = DEVICE_DT_GET_ONE(usb_audio_hp);

/*
 * Called from the USB device stack context when the host sends an audio OUT
 * packet.  Keep it non-blocking: stash the PCM and wake the audio thread,
 * which owns the (potentially blocking) I2S submission.  We must free the
 * buffer ourselves.
 */
static void data_received(const struct device *dev, struct net_buf *buffer,
                          size_t size)
{
    ARG_UNUSED(dev);

    if (buffer == NULL) {
        return;
    }

    if (size > 0) {
        uint32_t put = ring_buf_put(&usb_pcm_rb, buffer->data, size);
        if (put < size) {
            LOG_WRN("USB PCM ring buffer full — dropping %u B",
                    (unsigned)(size - put));
        }
        k_sem_give(&pcm_sem);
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

static void usb_audio_thread(void *a, void *b, void *c)
{
    ARG_UNUSED(a);
    ARG_UNUSED(b);
    ARG_UNUSED(c);

    static int16_t frame[FRAME_SAMPLES];
    bool streaming = false;

    for (;;) {
        if (k_sem_take(&pcm_sem, K_MSEC(IDLE_STOP_MS)) != 0) {
            /* No packets for IDLE_STOP_MS: the host closed the stream. */
            if (streaming) {
                aux_port_stream_stop();
                streaming = false;
                LOG_INF("USB audio stream stopped (idle)");
            }
            continue;
        }

        while (ring_buf_size_get(&usb_pcm_rb) >= FRAME_BYTES) {
            if (ring_buf_get(&usb_pcm_rb, (uint8_t *)frame, FRAME_BYTES) <
                FRAME_BYTES) {
                break;
            }

            if (!streaming) {
                if (aux_port_stream_start(SR_HZ, FRAME_US, N_CH) != 0) {
                    break;
                }
                streaming = true;
                LOG_INF("USB audio stream started");
            }

            if (aux_port_submit_pcm(frame, FRAME_SAMPLES) < 0) {
                /* Underrun or momentary slab exhaustion — force a clean
                 * restart on the next frame. */
                streaming = false;
            }
        }
    }
}

K_THREAD_DEFINE(usb_audio_tid, 1280, usb_audio_thread, NULL, NULL, NULL,
                K_PRIO_PREEMPT(10), 0, 0);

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
