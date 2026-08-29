/*
 * Copyright (c) 2025 The ZMK Contributors
 * SPDX-License-Identifier: MIT
 */

/*
 * BT LE Audio unicast sink for kbaux.
 *
 * Pipeline:
 *   BT LE Audio source → up to 2 CIS (L + R mono LC3 streams)
 *   → lc3_decode() per channel → interleave → aux_port_push() → I2S
 *
 * The host sends one stream_recv() callback per CIS per interval.  We
 * buffer each channel's decoded PCM and submit to I2S when all active
 * channels have been received for that interval.
 *
 * Single-channel sources work too: the mono PCM is duplicated to both
 * I2S channels.
 *
 * Advertising: ble.c includes PACS and ASCS UUIDs when CONFIG_ZMK_BT_AUDIO=y.
 */

#include <zephyr/kernel.h>
#include <zephyr/bluetooth/bluetooth.h>
#include <zephyr/bluetooth/conn.h>
#include <zephyr/bluetooth/audio/audio.h>
#include <zephyr/bluetooth/audio/lc3.h>
#include <zephyr/bluetooth/audio/pacs.h>
#include <zephyr/bluetooth/audio/bap.h>
#include <zephyr/logging/log.h>
#include <lc3.h>
#include <string.h>

#include <zmk/aux_port.h>

LOG_MODULE_REGISTER(zmk_bt_audio, CONFIG_ZMK_LOG_LEVEL);

#define MAX_STREAMS          2
#define MAX_SAMPLES_PER_FRAME (48000 / 100)  /* 480 @ 48 kHz, 10 ms */

/* liblc3: lc3_decoder_size(10000, 48000) ≈ 3140 B; 4096 covers all rates */
#define LC3_DEC_MEM_BYTES 4096

/* --------------------------------------------------------------------------
 * Per-channel state
 * -------------------------------------------------------------------------- */

struct audio_ch {
    struct bt_bap_stream   stream;
    uint8_t                dec_mem[LC3_DEC_MEM_BYTES] __aligned(4);
    lc3_decoder_t          dec;
    int16_t                pcm[MAX_SAMPLES_PER_FRAME];
    enum bt_audio_location location; /* FRONT_LEFT, FRONT_RIGHT, or MONO */
    bool                   active;
    bool                   pcm_ready; /* decoded PCM waiting for the other channel */
};

static struct audio_ch chs[MAX_STREAMS];

/* Shared stream parameters (all active streams must negotiate the same) */
static uint32_t active_sample_rate;
static uint32_t active_frame_dur_us;
static uint8_t  n_active;    /* number of CIS that have started */
static uint8_t  n_ready;     /* channels with fresh PCM this interval */

/* Final interleaved stereo buffer sent to I2S */
static int16_t mix_buf[MAX_SAMPLES_PER_FRAME * 2];

/* Serialise stream_recv across the two channels (BT RX is single-thread but
 * belt-and-suspenders for future multi-core port). */
static K_MUTEX_DEFINE(recv_mutex);

/* --------------------------------------------------------------------------
 * Helpers
 * -------------------------------------------------------------------------- */

static struct audio_ch *ch_from_stream(struct bt_bap_stream *s)
{
    for (int i = 0; i < MAX_STREAMS; i++) {
        if (&chs[i].stream == s) {
            return &chs[i];
        }
    }
    return NULL;
}

static struct audio_ch *ch_alloc(void)
{
    for (int i = 0; i < MAX_STREAMS; i++) {
        if (!chs[i].active) {
            return &chs[i];
        }
    }
    return NULL;
}

/*
 * Build the stereo I2S frame from whichever channels have data.
 * Mono sources are duplicated; stereo sources are placed L/R.
 */
static void mix_and_submit(int n_samples)
{
    if (n_active == 1) {
        /* Mono: find the one active channel and duplicate it. */
        struct audio_ch *ch = NULL;
        for (int i = 0; i < MAX_STREAMS; i++) {
            if (chs[i].active) {
                ch = &chs[i];
                break;
            }
        }
        if (!ch) {
            return;
        }
        for (int i = 0; i < n_samples; i++) {
            mix_buf[2 * i]     = ch->pcm[i];
            mix_buf[2 * i + 1] = ch->pcm[i];
        }
    } else {
        /* Stereo: identify L and R by channel location. */
        struct audio_ch *left  = NULL;
        struct audio_ch *right = NULL;
        for (int i = 0; i < MAX_STREAMS; i++) {
            if (!chs[i].active) {
                continue;
            }
            if (chs[i].location & BT_AUDIO_LOCATION_FRONT_RIGHT) {
                right = &chs[i];
            } else {
                left = &chs[i];
            }
        }
        /* Fall back to slot order if location is unset */
        if (!left || !right) {
            left  = &chs[0];
            right = &chs[1];
        }
        for (int i = 0; i < n_samples; i++) {
            mix_buf[2 * i]     = left->pcm[i];
            mix_buf[2 * i + 1] = right->pcm[i];
        }
    }

    int ret = aux_port_push(ZMK_AUX_SRC_BT, active_sample_rate, 2, mix_buf,
                            (size_t)(n_samples * 2));
    /* -EBUSY: USB owns the sink. -ENOSPC: FIFO full (host outrunning us).
     * Both are expected transients — just drop the frame. */
    if (ret < 0 && ret != -EBUSY && ret != -ENOSPC) {
        LOG_WRN("PCM push failed: %d", ret);
    }
}

/* --------------------------------------------------------------------------
 * BAP stream operations
 * -------------------------------------------------------------------------- */

static void stream_configured(struct bt_bap_stream *stream,
                               const struct bt_bap_qos_cfg_pref *pref)
{
    LOG_INF("Audio stream %p configured", (void *)stream);
}

static void stream_qos_set(struct bt_bap_stream *stream)
{
    LOG_INF("Audio stream %p QoS set: interval %u us",
            (void *)stream, stream->qos->interval);
}

static void stream_enabled(struct bt_bap_stream *stream)
{
    LOG_INF("Audio stream %p enabled", (void *)stream);
}

static void stream_started(struct bt_bap_stream *stream)
{
    struct audio_ch *ch = ch_from_stream(stream);

    if (!ch) {
        LOG_ERR("Unknown stream %p in started", (void *)stream);
        return;
    }

    size_t required = lc3_decoder_size((int)active_frame_dur_us,
                                       (int)active_sample_rate);
    if (required > LC3_DEC_MEM_BYTES) {
        LOG_ERR("LC3 decoder needs %zu B, only %d available",
                required, LC3_DEC_MEM_BYTES);
        return;
    }

    ch->dec = lc3_setup_decoder((int)active_frame_dur_us,
                                 (int)active_sample_rate,
                                 0,
                                 ch->dec_mem);
    if (!ch->dec) {
        LOG_ERR("LC3 decoder setup failed for stream %p", (void *)stream);
        return;
    }
    n_ready = 0;
    n_active++;
    LOG_INF("Audio stream %p started (%u active)", (void *)stream, n_active);

    /* The I2S sink starts implicitly on the first pushed PCM frame. */
}

static void stream_metadata_updated(struct bt_bap_stream *stream)
{
    LOG_DBG("Audio stream %p metadata updated", (void *)stream);
}

static void stream_disabled(struct bt_bap_stream *stream)
{
    LOG_INF("Audio stream %p disabled", (void *)stream);
}

static void stream_stopped(struct bt_bap_stream *stream, uint8_t reason)
{
    struct audio_ch *ch = ch_from_stream(stream);

    if (ch) {
        ch->active    = false;
        ch->pcm_ready = false;
        ch->dec       = NULL;
        if (n_active > 0) {
            n_active--;
        }
    }

    LOG_INF("Audio stream %p stopped (reason 0x%02x, %u remaining)",
            (void *)stream, reason, n_active);

    if (n_active == 0) {
        /* Stop pushing; the sink releases itself after a sustained underrun. */
        n_ready = 0;
    }
}

static void stream_recv(struct bt_bap_stream *stream,
                        const struct bt_iso_recv_info *info,
                        struct net_buf *buf)
{
    struct audio_ch *ch = ch_from_stream(stream);

    if (!ch || !ch->dec) {
        return;
    }

    int n_samples = (int)(active_sample_rate * active_frame_dur_us / 1000000U);

    if (!(info->flags & BT_ISO_FLAGS_VALID)) {
        /* Packet loss: let liblc3 generate PLC output. */
        lc3_decode(ch->dec, NULL, 0, LC3_PCM_FORMAT_S16, ch->pcm, 1);
    } else {
        int ret = lc3_decode(ch->dec, buf->data, (int)buf->len,
                             LC3_PCM_FORMAT_S16, ch->pcm, 1);
        if (ret < 0) {
            LOG_ERR("LC3 decode error %d on stream %p", ret, (void *)stream);
            /* Fill silence so the other channel still gets submitted. */
            memset(ch->pcm, 0, n_samples * sizeof(int16_t));
        }
    }

    k_mutex_lock(&recv_mutex, K_FOREVER);

    ch->pcm_ready = true;
    n_ready++;

    if (n_ready >= n_active) {
        /* All channels have data — mix and send to I2S. */
        mix_and_submit(n_samples);
        for (int i = 0; i < MAX_STREAMS; i++) {
            chs[i].pcm_ready = false;
        }
        n_ready = 0;
    }

    k_mutex_unlock(&recv_mutex);
}

static struct bt_bap_stream_ops stream_ops = {
    .configured       = stream_configured,
    .qos_set          = stream_qos_set,
    .enabled          = stream_enabled,
    .started          = stream_started,
    .metadata_updated = stream_metadata_updated,
    .disabled         = stream_disabled,
    .stopped          = stream_stopped,
    .recv             = stream_recv,
};

/* --------------------------------------------------------------------------
 * Codec capability: LC3 mono, 16/24/48 kHz, 7.5/10 ms
 * -------------------------------------------------------------------------- */

static const struct bt_audio_codec_cap lc3_codec_cap =
    BT_AUDIO_CODEC_CAP_LC3(
        BT_AUDIO_CODEC_CAP_FREQ_16KHZ |
        BT_AUDIO_CODEC_CAP_FREQ_24KHZ |
        BT_AUDIO_CODEC_CAP_FREQ_48KHZ,
        BT_AUDIO_CODEC_CAP_DURATION_7_5 | BT_AUDIO_CODEC_CAP_DURATION_10,
        BT_AUDIO_CODEC_CAP_CHAN_COUNT_SUPPORT(1),
        40u,   /* min octets per codec frame */
        120u,  /* max octets per codec frame */
        1u,    /* max codec frames per SDU */
        BT_AUDIO_CONTEXT_TYPE_MEDIA | BT_AUDIO_CONTEXT_TYPE_UNSPECIFIED);

static struct bt_pacs_cap sink_cap = {
    .codec_cap = &lc3_codec_cap,
};

/* --------------------------------------------------------------------------
 * BAP unicast server callbacks
 * -------------------------------------------------------------------------- */

static int lc3_config_cb(struct bt_conn *conn,
                          const struct bt_bap_ep *ep,
                          enum bt_audio_dir dir,
                          const struct bt_audio_codec_cfg *codec_cfg,
                          struct bt_bap_stream **stream,
                          struct bt_bap_qos_cfg_pref *const pref,
                          struct bt_bap_ascs_rsp *rsp)
{
    struct audio_ch *ch = ch_alloc();

    if (!ch) {
        LOG_ERR("No free audio channel slots");
        *rsp = BT_BAP_ASCS_RSP(BT_BAP_ASCS_RSP_CODE_NO_MEM, BT_BAP_ASCS_REASON_NONE);
        return -ENOMEM;
    }

    int freq_val = bt_audio_codec_cfg_get_freq(codec_cfg);
    int dur_val  = bt_audio_codec_cfg_get_frame_dur(codec_cfg);
    int octets   = bt_audio_codec_cfg_get_octets_per_frame(codec_cfg);

    if (freq_val < 0 || dur_val < 0 || octets < 0) {
        LOG_ERR("Failed to parse codec config");
        *rsp = BT_BAP_ASCS_RSP(BT_BAP_ASCS_RSP_CODE_CONF_REJECTED,
                                BT_BAP_ASCS_REASON_CODEC_DATA);
        return -EINVAL;
    }

    active_sample_rate  = bt_audio_codec_cfg_freq_to_freq_hz(freq_val);
    active_frame_dur_us = bt_audio_codec_cfg_frame_dur_to_frame_dur_us(dur_val);

    /* Read channel allocation (FRONT_LEFT / FRONT_RIGHT / MONO) */
    enum bt_audio_location loc = BT_AUDIO_LOCATION_MONO_AUDIO;
    bt_audio_codec_cfg_get_chan_allocation(codec_cfg, &loc, true);
    ch->location = loc;
    ch->active   = true;

    LOG_INF("LC3 config on ch %zu: %u Hz, %u us frame, %d octets, loc 0x%x",
            ch - chs, active_sample_rate, active_frame_dur_us, octets,
            (unsigned)ch->location);

    *stream = &ch->stream;
    bt_bap_stream_cb_register(*stream, &stream_ops);

    *pref = (struct bt_bap_qos_cfg_pref){
        .unframed_supported = true,
        .phy                = BT_GAP_LE_PHY_2M,
        .rtn                = 2u,
        .latency            = 10u,
        .pd_min             = 10000u,
        .pd_max             = 40000u,
        .pref_pd_min        = 10000u,
        .pref_pd_max        = 20000u,
    };
    *rsp = BT_BAP_ASCS_RSP(BT_BAP_ASCS_RSP_CODE_SUCCESS, BT_BAP_ASCS_REASON_NONE);
    return 0;
}

static int lc3_reconfig_cb(struct bt_bap_stream *stream,
                            enum bt_audio_dir dir,
                            const struct bt_audio_codec_cfg *codec_cfg,
                            struct bt_bap_qos_cfg_pref *const pref,
                            struct bt_bap_ascs_rsp *rsp)
{
    int freq_val = bt_audio_codec_cfg_get_freq(codec_cfg);
    int dur_val  = bt_audio_codec_cfg_get_frame_dur(codec_cfg);

    if (freq_val < 0 || dur_val < 0) {
        *rsp = BT_BAP_ASCS_RSP(BT_BAP_ASCS_RSP_CODE_CONF_REJECTED,
                                BT_BAP_ASCS_REASON_CODEC_DATA);
        return -EINVAL;
    }

    active_sample_rate  = bt_audio_codec_cfg_freq_to_freq_hz(freq_val);
    active_frame_dur_us = bt_audio_codec_cfg_frame_dur_to_frame_dur_us(dur_val);

    struct audio_ch *ch = ch_from_stream(stream);
    if (ch) {
        enum bt_audio_location loc = BT_AUDIO_LOCATION_MONO_AUDIO;
        bt_audio_codec_cfg_get_chan_allocation(codec_cfg, &loc, true);
        ch->location = loc;
    }

    *pref = (struct bt_bap_qos_cfg_pref){
        .unframed_supported = true,
        .phy                = BT_GAP_LE_PHY_2M,
        .rtn                = 2u,
        .latency            = 10u,
        .pd_min             = 10000u,
        .pd_max             = 40000u,
        .pref_pd_min        = 10000u,
        .pref_pd_max        = 20000u,
    };
    *rsp = BT_BAP_ASCS_RSP(BT_BAP_ASCS_RSP_CODE_SUCCESS, BT_BAP_ASCS_REASON_NONE);
    return 0;
}

static int lc3_qos_cb(struct bt_bap_stream *stream,
                       const struct bt_bap_qos_cfg *qos,
                       struct bt_bap_ascs_rsp *rsp)
{
    LOG_INF("QoS: interval %u us, latency %u ms, SDU %u B",
            qos->interval, qos->latency, qos->sdu);
    *rsp = BT_BAP_ASCS_RSP(BT_BAP_ASCS_RSP_CODE_SUCCESS, BT_BAP_ASCS_REASON_NONE);
    return 0;
}

static int lc3_enable_cb(struct bt_bap_stream *stream,
                          const uint8_t meta[], size_t meta_len,
                          struct bt_bap_ascs_rsp *rsp)
{
    *rsp = BT_BAP_ASCS_RSP(BT_BAP_ASCS_RSP_CODE_SUCCESS, BT_BAP_ASCS_REASON_NONE);
    return 0;
}

static int lc3_start_cb(struct bt_bap_stream *stream, struct bt_bap_ascs_rsp *rsp)
{
    *rsp = BT_BAP_ASCS_RSP(BT_BAP_ASCS_RSP_CODE_SUCCESS, BT_BAP_ASCS_REASON_NONE);
    return 0;
}

static int lc3_metadata_cb(struct bt_bap_stream *stream,
                            const uint8_t meta[], size_t meta_len,
                            struct bt_bap_ascs_rsp *rsp)
{
    *rsp = BT_BAP_ASCS_RSP(BT_BAP_ASCS_RSP_CODE_SUCCESS, BT_BAP_ASCS_REASON_NONE);
    return 0;
}

static int lc3_disable_cb(struct bt_bap_stream *stream, struct bt_bap_ascs_rsp *rsp)
{
    *rsp = BT_BAP_ASCS_RSP(BT_BAP_ASCS_RSP_CODE_SUCCESS, BT_BAP_ASCS_REASON_NONE);
    return 0;
}

static int lc3_stop_cb(struct bt_bap_stream *stream, struct bt_bap_ascs_rsp *rsp)
{
    *rsp = BT_BAP_ASCS_RSP(BT_BAP_ASCS_RSP_CODE_SUCCESS, BT_BAP_ASCS_REASON_NONE);
    return 0;
}

static int lc3_release_cb(struct bt_bap_stream *stream, struct bt_bap_ascs_rsp *rsp)
{
    struct audio_ch *ch = ch_from_stream(stream);

    if (ch) {
        ch->active    = false;
        ch->pcm_ready = false;
        ch->dec       = NULL;
        if (n_active > 0) {
            n_active--;
        }
    }

    if (n_active == 0) {
        n_ready = 0;
    }

    *rsp = BT_BAP_ASCS_RSP(BT_BAP_ASCS_RSP_CODE_SUCCESS, BT_BAP_ASCS_REASON_NONE);
    return 0;
}

static const struct bt_bap_unicast_server_cb unicast_server_cb = {
    .config   = lc3_config_cb,
    .reconfig = lc3_reconfig_cb,
    .qos      = lc3_qos_cb,
    .enable   = lc3_enable_cb,
    .start    = lc3_start_cb,
    .metadata = lc3_metadata_cb,
    .disable  = lc3_disable_cb,
    .stop     = lc3_stop_cb,
    .release  = lc3_release_cb,
};

/* --------------------------------------------------------------------------
 * Initialization
 * -------------------------------------------------------------------------- */

static int bt_audio_init(void)
{
    int ret;

    ret = bt_pacs_cap_register(BT_AUDIO_DIR_SINK, &sink_cap);
    if (ret < 0) {
        LOG_ERR("PACS cap register failed: %d", ret);
        return ret;
    }

    ret = bt_pacs_set_available_contexts(
        BT_AUDIO_DIR_SINK,
        BT_AUDIO_CONTEXT_TYPE_MEDIA | BT_AUDIO_CONTEXT_TYPE_UNSPECIFIED);
    if (ret < 0) {
        LOG_WRN("PACS set available contexts failed: %d", ret);
    }

    ret = bt_pacs_set_supported_contexts(
        BT_AUDIO_DIR_SINK,
        BT_AUDIO_CONTEXT_TYPE_MEDIA | BT_AUDIO_CONTEXT_TYPE_UNSPECIFIED);
    if (ret < 0) {
        LOG_WRN("PACS set supported contexts failed: %d", ret);
    }

    ret = bt_bap_unicast_server_register_cb(&unicast_server_cb);
    if (ret < 0) {
        LOG_ERR("BAP unicast server register failed: %d", ret);
        return ret;
    }

    LOG_INF("kbaux: BT Audio sink ready (%d stream slots)", MAX_STREAMS);
    return 0;
}

SYS_INIT(bt_audio_init, APPLICATION, CONFIG_ZMK_BT_AUDIO_INIT_PRIORITY);
