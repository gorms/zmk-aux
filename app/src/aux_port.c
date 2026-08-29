/*
 * Copyright (c) 2025 The ZMK Contributors
 * SPDX-License-Identifier: MIT
 */

#include <zephyr/kernel.h>
#include <zephyr/device.h>
#include <zephyr/drivers/i2s.h>
#include <zephyr/logging/log.h>
#include <zephyr/sys/ring_buffer.h>
#include <string.h>

#include <zmk/aux_port.h>

LOG_MODULE_REGISTER(zmk_aux_port, CONFIG_ZMK_LOG_LEVEL);

#define I2S_NODE DT_NODELABEL(i2s0)

#define MAX_SAMPLE_RATE  48000
#define MAX_CHANNELS     2
#define BYTES_PER_SAMPLE sizeof(int16_t)

/* DMA block granularity. Runtime block size derives from the stream format. */
#define BLOCK_MS       10
#define MAX_BLOCK_SIZE (MAX_SAMPLE_RATE / 1000 * BLOCK_MS * MAX_CHANNELS * BYTES_PER_SAMPLE)

/* I2S DMA staging: 4 blocks (~40 ms) fed by the driver at real time. */
#define NUM_BLOCKS 4
K_MEM_SLAB_DEFINE_STATIC(i2s_tx_slab, MAX_BLOCK_SIZE, NUM_BLOCKS, 4);

/* Elastic PCM buffer sources push into (~60 ms), bridging clock domains. */
#define FIFO_BYTES (MAX_BLOCK_SIZE * 6)
RING_BUF_DECLARE(pcm_fifo, FIFO_BYTES);

/* Accumulate ~20 ms before starting the I2S clock, to give the drain runway. */
#define PREBUFFER_BYTES      (MAX_BLOCK_SIZE * 2)
#define PREBUFFER_TIMEOUT_MS 30

/* Release the sink after this many consecutive silent (starved) blocks. */
#define RELEASE_BLOCKS 8 /* ~80 ms */

/*
 * A single I2S sink shared by multiple audio sources (BT LE Audio, USB Audio).
 * Sources push PCM into pcm_fifo; the TX thread drains it into DMA blocks at
 * real time. aux_mutex guards the arbitration state and FIFO access; all
 * blocking I2S calls happen outside it.
 */
static K_MUTEX_DEFINE(aux_mutex);
static K_SEM_DEFINE(wake_sem, 0, 1);

static const struct device *i2s_dev;

static enum zmk_aux_source active_source; /* 0 = sink idle */
static uint32_t cur_sr;                   /* requested stream format */
static uint8_t  cur_ch;
static bool     stream_running;
static bool     restart_pending;          /* owner changed format mid-stream */

static size_t block_size; /* current DMA block size; TX-thread owned once running */

static size_t block_size_for(uint32_t sr, uint8_t ch)
{
    return (sr / 1000) * BLOCK_MS * ch * BYTES_PER_SAMPLE;
}

int aux_port_push(enum zmk_aux_source source, uint32_t sample_rate_hz,
                  uint8_t n_channels, const int16_t *pcm, size_t n_samples)
{
    if (pcm == NULL || n_samples == 0) {
        return -EINVAL;
    }

    size_t bytes = n_samples * BYTES_PER_SAMPLE;

    k_mutex_lock(&aux_mutex, K_FOREVER);

    if (active_source != 0 && source < active_source) {
        k_mutex_unlock(&aux_mutex);
        return -EBUSY; /* a higher-priority source owns the sink */
    }

    bool claim        = (source != active_source);
    bool format_change = (sample_rate_hz != cur_sr) || (n_channels != cur_ch);

    if (claim) {
        active_source = source;
        ring_buf_reset(&pcm_fifo); /* drop the preempted source's stale PCM */
    }
    if (claim || format_change) {
        cur_sr = sample_rate_hz;
        cur_ch = n_channels;
        if (stream_running) {
            restart_pending = true; /* TX thread reconfigures to the new format */
        }
    }

    uint32_t put = ring_buf_put(&pcm_fifo, (const uint8_t *)pcm, bytes);

    k_mutex_unlock(&aux_mutex);
    k_sem_give(&wake_sem);

    return (put < bytes) ? -ENOSPC : 0;
}

/* Configure, prime from the prebuffered FIFO, and start I2S. TX-thread only. */
static int i2s_start_stream(uint32_t sr, uint8_t ch)
{
    block_size = block_size_for(sr, ch);
    if (block_size == 0 || block_size > MAX_BLOCK_SIZE) {
        LOG_ERR("Bad block size %zu (%u Hz, %u ch)", block_size, sr, ch);
        return -EINVAL;
    }

    struct i2s_config cfg = {
        .word_size      = 16,
        .channels       = ch,
        .format         = I2S_FMT_DATA_FORMAT_I2S,
        .options        = I2S_OPT_FRAME_CLK_MASTER | I2S_OPT_BIT_CLK_MASTER,
        .frame_clk_freq = sr,
        .mem_slab       = &i2s_tx_slab,
        .block_size     = block_size,
        .timeout        = 2000,
    };

    int ret = i2s_configure(i2s_dev, I2S_DIR_TX, &cfg);
    if (ret < 0) {
        LOG_ERR("I2S configure failed: %d", ret);
        return ret;
    }

    /* Queue two blocks before START so the DMA pipeline is primed. */
    for (int i = 0; i < 2; i++) {
        void *block;
        if (k_mem_slab_alloc(&i2s_tx_slab, &block, K_NO_WAIT) < 0) {
            break;
        }

        k_mutex_lock(&aux_mutex, K_FOREVER);
        if (ring_buf_size_get(&pcm_fifo) >= block_size) {
            ring_buf_get(&pcm_fifo, block, block_size);
        } else {
            memset(block, 0, block_size);
        }
        k_mutex_unlock(&aux_mutex);

        if (i2s_write(i2s_dev, block, block_size) < 0) {
            k_mem_slab_free(&i2s_tx_slab, block);
            LOG_ERR("I2S prime write failed");
            return -EIO;
        }
    }

    ret = i2s_trigger(i2s_dev, I2S_DIR_TX, I2S_TRIGGER_START);
    if (ret < 0) {
        LOG_ERR("I2S start trigger failed: %d", ret);
        return ret;
    }

    LOG_INF("I2S TX started: %u Hz, %u ch, %zu B/block", sr, ch, block_size);
    return 0;
}

static void tx_thread(void *a, void *b, void *c)
{
    ARG_UNUSED(a);
    ARG_UNUSED(b);
    ARG_UNUSED(c);

    for (;;) {
        /* Wait until a source claims the sink. */
        do {
            k_sem_take(&wake_sem, K_FOREVER);
            k_mutex_lock(&aux_mutex, K_FOREVER);
            bool claimed = (active_source != 0);
            k_mutex_unlock(&aux_mutex);
            if (claimed) {
                break;
            }
        } while (true);

        /* Let a little audio accumulate before starting the I2S clock. */
        for (int waited = 0; waited < PREBUFFER_TIMEOUT_MS; waited += 2) {
            k_mutex_lock(&aux_mutex, K_FOREVER);
            size_t avail = ring_buf_size_get(&pcm_fifo);
            k_mutex_unlock(&aux_mutex);
            if (avail >= PREBUFFER_BYTES) {
                break;
            }
            k_msleep(2);
        }

        k_mutex_lock(&aux_mutex, K_FOREVER);
        uint32_t sr = cur_sr;
        uint8_t  ch = cur_ch;
        restart_pending = false;
        stream_running  = true;
        k_mutex_unlock(&aux_mutex);

        if (i2s_start_stream(sr, ch) < 0) {
            k_mutex_lock(&aux_mutex, K_FOREVER);
            stream_running = false;
            active_source  = 0;
            k_mutex_unlock(&aux_mutex);
            continue;
        }

        /* Steady state: one DMA block per real-time period. The blocking slab
         * alloc paces this loop — the driver frees a block each time it drains
         * one, so we produce exactly as fast as the I2S clock consumes. */
        int underrun = 0;
        for (;;) {
            void *block;
            if (k_mem_slab_alloc(&i2s_tx_slab, &block, K_FOREVER) < 0) {
                continue;
            }

            k_mutex_lock(&aux_mutex, K_FOREVER);
            bool restart  = restart_pending;
            bool teardown = false;

            if (restart) {
                stream_running = false;
            } else if (ring_buf_size_get(&pcm_fifo) >= block_size) {
                ring_buf_get(&pcm_fifo, block, block_size);
                underrun = 0;
            } else {
                memset(block, 0, block_size); /* starved: emit a silent block */
                if (++underrun >= RELEASE_BLOCKS) {
                    teardown       = true;
                    stream_running = false;
                    active_source  = 0;
                }
            }
            k_mutex_unlock(&aux_mutex);

            if (restart || teardown) {
                k_mem_slab_free(&i2s_tx_slab, block);
                i2s_trigger(i2s_dev, I2S_DIR_TX, I2S_TRIGGER_DRAIN);
                if (teardown) {
                    LOG_INF("I2S TX released (idle)");
                }
                break; /* restart: owner still set, re-enter to reconfigure */
            }

            if (i2s_write(i2s_dev, block, block_size) < 0) {
                k_mem_slab_free(&i2s_tx_slab, block);
                LOG_ERR("I2S write failed — resetting sink");
                i2s_trigger(i2s_dev, I2S_DIR_TX, I2S_TRIGGER_DROP);
                k_mutex_lock(&aux_mutex, K_FOREVER);
                stream_running = false;
                active_source  = 0;
                k_mutex_unlock(&aux_mutex);
                break;
            }
        }
    }
}

K_THREAD_DEFINE(aux_tx_tid, 2048, tx_thread, NULL, NULL, NULL,
                K_PRIO_PREEMPT(9), 0, 0);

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
