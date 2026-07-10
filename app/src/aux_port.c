/*
 * Copyright (c) 2025 The ZMK Contributors
 * SPDX-License-Identifier: MIT
 */

#include <zephyr/kernel.h>
#include <zephyr/device.h>
#include <zephyr/drivers/i2s.h>
#include <zephyr/logging/log.h>
#include <string.h>

#include <zmk/aux_port.h>

LOG_MODULE_REGISTER(zmk_aux_port, CONFIG_ZMK_LOG_LEVEL);

#define I2S_NODE DT_NODELABEL(i2s0)

/*
 * Compile-time maximum block size: stereo 48kHz 16-bit 10ms.
 * Actual runtime block size is computed from stream parameters.
 */
#define MAX_SAMPLE_RATE   48000
#define MAX_CHANNELS      2
#define MAX_FRAME_MS      10
#define BYTES_PER_SAMPLE  sizeof(int16_t)
#define MAX_BLOCK_SIZE    (MAX_SAMPLE_RATE / 1000 * MAX_FRAME_MS * MAX_CHANNELS * BYTES_PER_SAMPLE)

/* Four blocks: ~40 ms of buffering to absorb BT jitter without underrun. */
#define NUM_BLOCKS 4

K_MEM_SLAB_DEFINE_STATIC(i2s_tx_slab, MAX_BLOCK_SIZE, NUM_BLOCKS, 4);

static const struct device *i2s_dev;
static bool stream_running;
static size_t block_size;

int aux_port_stream_start(uint32_t sample_rate_hz, uint32_t frame_duration_us,
                          uint8_t n_channels)
{
    if (stream_running) {
        return 0;
    }

    size_t computed = (sample_rate_hz * frame_duration_us / 1000000U)
                      * n_channels * BYTES_PER_SAMPLE;

    if (computed > MAX_BLOCK_SIZE) {
        LOG_ERR("Block size %zu exceeds max %d", computed, MAX_BLOCK_SIZE);
        return -EINVAL;
    }

    block_size = computed;

    struct i2s_config cfg = {
        .word_size    = 16,
        .channels     = n_channels,
        .format       = I2S_FMT_DATA_FORMAT_I2S,
        .options      = I2S_OPT_FRAME_CLK_MASTER | I2S_OPT_BIT_CLK_MASTER,
        .frame_clk_freq = sample_rate_hz,
        .mem_slab     = &i2s_tx_slab,
        .block_size   = block_size,
        .timeout      = 2000,
    };

    int ret = i2s_configure(i2s_dev, I2S_DIR_TX, &cfg);
    if (ret < 0) {
        LOG_ERR("I2S configure failed: %d", ret);
        return ret;
    }

    /* Pre-queue two silent frames so the DMA pipeline is primed before START. */
    for (int i = 0; i < 2; i++) {
        void *block;
        ret = k_mem_slab_alloc(&i2s_tx_slab, &block, K_NO_WAIT);
        if (ret < 0) {
            LOG_ERR("Slab alloc failed during prime: %d", ret);
            return ret;
        }
        memset(block, 0, block_size);
        ret = i2s_write(i2s_dev, block, block_size);
        if (ret < 0) {
            k_mem_slab_free(&i2s_tx_slab, block);
            LOG_ERR("I2S prime write failed: %d", ret);
            return ret;
        }
    }

    ret = i2s_trigger(i2s_dev, I2S_DIR_TX, I2S_TRIGGER_START);
    if (ret < 0) {
        LOG_ERR("I2S start trigger failed: %d", ret);
        return ret;
    }

    stream_running = true;
    LOG_INF("I2S TX started: %u Hz, %u us frame, %u ch, %zu B/block",
            sample_rate_hz, frame_duration_us, n_channels, block_size);
    return 0;
}

void aux_port_stream_stop(void)
{
    if (!stream_running) {
        return;
    }

    /* DRAIN waits for queued blocks to finish before stopping. */
    i2s_trigger(i2s_dev, I2S_DIR_TX, I2S_TRIGGER_DRAIN);
    stream_running = false;
    LOG_INF("I2S TX stopped");
}

int aux_port_submit_pcm(const int16_t *pcm, size_t n_samples)
{
    if (!stream_running) {
        return -EAGAIN;
    }

    size_t bytes = n_samples * BYTES_PER_SAMPLE;

    if (bytes > block_size) {
        LOG_ERR("PCM frame (%zu B) exceeds block size (%zu B)", bytes, block_size);
        return -EINVAL;
    }

    void *block;
    /* Wait up to one frame period (10 ms) for a free slab block. */
    int ret = k_mem_slab_alloc(&i2s_tx_slab, &block, K_MSEC(10));
    if (ret < 0) {
        LOG_WRN("TX slab exhausted — dropping audio frame");
        return ret;
    }

    memcpy(block, pcm, bytes);

    /* Zero-pad if frame is shorter than block_size (e.g. different frame config). */
    if (bytes < block_size) {
        memset((uint8_t *)block + bytes, 0, block_size - bytes);
    }

    ret = i2s_write(i2s_dev, block, block_size);
    if (ret < 0) {
        k_mem_slab_free(&i2s_tx_slab, block);
        LOG_ERR("I2S write failed: %d", ret);

        /* Underrun recovery: drop state and let bt_audio restart the stream. */
        stream_running = false;
        return ret;
    }

    return 0;
}

static int aux_port_init(void)
{
    i2s_dev = DEVICE_DT_GET(I2S_NODE);
    if (!device_is_ready(i2s_dev)) {
        LOG_ERR("I2S device not ready");
        return -ENODEV;
    }

    LOG_INF("kbaux: I2S device ready");
    return 0;
}

SYS_INIT(aux_port_init, APPLICATION, CONFIG_APPLICATION_INIT_PRIORITY);
