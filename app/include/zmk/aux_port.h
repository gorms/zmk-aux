/*
 * Copyright (c) 2025 The ZMK Contributors
 * SPDX-License-Identifier: MIT
 */

#pragma once

#include <stdint.h>
#include <stddef.h>

/**
 * Configure and start the I2S TX stream.
 *
 * @param sample_rate_hz  PCM sample rate (must match codec negotiation)
 * @param frame_duration_us  LC3 frame duration in microseconds (7500 or 10000)
 * @param n_channels  Number of audio channels (1 or 2)
 * @return 0 on success, negative errno on failure
 */
int aux_port_stream_start(uint32_t sample_rate_hz, uint32_t frame_duration_us,
                          uint8_t n_channels);

/** Stop the I2S TX stream and drain pending blocks. */
void aux_port_stream_stop(void);

/**
 * Submit one decoded PCM frame to the I2S TX queue.
 *
 * Must be called from a thread context (not ISR). Blocks briefly when the
 * TX slab is exhausted (i.e. I2S is not consuming fast enough).
 *
 * @param pcm     Interleaved 16-bit signed PCM samples
 * @param n_samples  Total samples (channels * samples_per_frame)
 * @return 0 on success, -EAGAIN if stream is not running, negative errno otherwise
 */
int aux_port_submit_pcm(const int16_t *pcm, size_t n_samples);
