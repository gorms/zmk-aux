/*
 * Copyright (c) 2025 The ZMK Contributors
 * SPDX-License-Identifier: MIT
 */

#pragma once

#include <stdint.h>
#include <stddef.h>

/**
 * Audio sources that can drive the single I2S sink, ordered by priority.
 * Higher value wins: an active USB stream preempts BT, and BT resumes
 * automatically once USB goes idle.
 */
enum zmk_aux_source {
    ZMK_AUX_SRC_BT  = 1,
    ZMK_AUX_SRC_USB = 2,
};

/**
 * Push interleaved PCM to the shared I2S sink. Non-blocking and size-agnostic:
 * the sink buffers samples in an internal FIFO and slices them into I2S DMA
 * blocks on its own, so callers may push whatever chunk size they have (a 1 ms
 * USB packet, a 10 ms LC3 frame, ...).
 *
 * The sink lifecycle is implicit: it starts on the first accepted push and
 * releases after a sustained underrun (the source stopped). Ownership is
 * arbitrated by @ref zmk_aux_source priority — a push from a source outranked
 * by the current owner is dropped; a push from an equal-or-higher source
 * (re)claims the sink, discarding any buffered PCM from the previous owner.
 *
 * Must be called from thread context (not ISR-safe only in the sense that it
 * takes a mutex; it never blocks on I/O).
 *
 * @param source          Submitting audio source
 * @param sample_rate_hz  PCM sample rate in Hz
 * @param n_channels      Channel count (interleaving of @p pcm)
 * @param pcm             Interleaved 16-bit signed PCM samples
 * @param n_samples       Total samples (n_channels * samples_per_channel)
 * @return 0 on success, -EBUSY if outranked by the current owner, -ENOSPC if
 *         the FIFO is full (source outrunning real time), -EINVAL on bad args
 */
int aux_port_push(enum zmk_aux_source source, uint32_t sample_rate_hz,
                  uint8_t n_channels, const int16_t *pcm, size_t n_samples);
