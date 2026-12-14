"""Matched filter and pulse compression.

For a known pulse s[k], k = 0..N-1, the matched filter computes

    y[q] = sum_k  x[q + k] * conj(s[k]) * w[k]

i.e. the correlation of the received stream with the (optionally windowed)
transmitted pulse. With w = 1 this is the filter that maximises the output SNR
(README, Milestone 3). Because x[q + k] starts at the sample where an echo
begins, the peak of |y| sits exactly at the echo's start sample, which is
tau * fs, so the sample index of a peak gives the round-trip delay directly.
"""

from __future__ import annotations

import numpy as np
from scipy import signal as sp_signal


def _weights(pulse: np.ndarray, window) -> np.ndarray:
    n = pulse.size
    if window is None:
        return np.ones(n)
    if isinstance(window, (str, tuple)):
        return sp_signal.windows.get_window(window, n, fftbins=False)
    w = np.asarray(window, dtype=float)
    if w.shape != (n,):
        raise ValueError("window array must have the same length as the pulse")
    return w


def matched_filter_taps(pulse: np.ndarray, window=None) -> np.ndarray:
    """FIR taps h[j] = conj(s[N-1-j]) w[N-1-j]: the time-reversed conjugate pulse."""
    pulse = np.asarray(pulse)
    c = np.conj(pulse) * _weights(pulse, window)
    return c[::-1]


def matched_filter(x: np.ndarray, pulse: np.ndarray, window=None) -> np.ndarray:
    """Correlate a 1-D stream with the pulse; output has the same length as ``x``.

    ``y[q]`` is the filter output for an echo starting at sample ``q``. The end
    of the stream is treated as zero-padded.
    """
    x = np.asarray(x)
    if x.ndim != 1:
        raise ValueError("x must be one-dimensional; use pulse_compress for matrices")
    n = np.asarray(pulse).size
    full = sp_signal.fftconvolve(x, matched_filter_taps(pulse, window))
    return full[n - 1 : n - 1 + x.size]


def pulse_compress(data: np.ndarray, pulse: np.ndarray, window=None) -> np.ndarray:
    """Pulse-compress a (pulse, fast-time) data matrix.

    The matrix is filtered as one continuous stream, so an echo that runs past
    the end of one PRI into the next row is compressed correctly. Returns an
    array of the same shape.
    """
    data = np.asarray(data)
    return matched_filter(data.ravel(), pulse, window).reshape(data.shape)


# ----------------------------------------------------------------------------
# Figures of merit for a (possibly windowed) filter, for a unit-amplitude pulse
# ----------------------------------------------------------------------------
def peak_response(pulse: np.ndarray, window=None) -> float:
    """Output peak amplitude for an echo of amplitude 1: sum_k w[k] |s[k]|^2."""
    pulse = np.asarray(pulse)
    return float(np.sum(_weights(pulse, window) * np.abs(pulse) ** 2))


def output_noise_gain(pulse: np.ndarray, window=None) -> float:
    """Noise power at the output divided by the input noise power: sum_k w^2 |s|^2."""
    pulse = np.asarray(pulse)
    return float(np.sum((_weights(pulse, window) * np.abs(pulse)) ** 2))


def output_snr_gain(pulse: np.ndarray, window=None) -> float:
    """SNR_out / SNR_in (linear). Equals N for the matched filter with |s| = 1."""
    return peak_response(pulse, window) ** 2 / output_noise_gain(pulse, window)


def mismatch_loss_db(pulse: np.ndarray, window=None) -> float:
    """SNR loss of a windowed filter relative to the matched filter [dB, <= 0]."""
    return 10.0 * np.log10(output_snr_gain(pulse, window) / output_snr_gain(pulse, None))
