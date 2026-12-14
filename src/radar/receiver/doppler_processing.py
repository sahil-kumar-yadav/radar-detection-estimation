"""Doppler processing: slow-time FFT, range-Doppler map, 2-D peaks and estimates.

After pulse compression (M3) a target occupies one range cell in every pulse, and
its complex value changes from pulse to pulse as a tone in the pulse index m:

    z[m] = a * G * exp(j * 2 pi * f_D * m * T_PRI) + noise            (README, M4)

An FFT across the pulses (slow time) is the bank of matched filters for such
tones. The result is the range-Doppler map ``RD[p, q]`` with Doppler bin ``p``
and range cell ``q``.

Conventions: the Doppler axis is ``fftshift``-ed, so row ``p`` of an ``nfft``-row
map has Doppler frequency ``(p - nfft/2) * PRF / nfft``; positive Doppler means
an approaching target (see M2.1).
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from scipy import ndimage
from scipy import signal as sp_signal

from radar.constants import SPEED_OF_LIGHT
from radar.receiver.matched_filter import output_noise_gain, peak_response, pulse_compress
from radar.receiver.range_processing import refine_peak_fft, refine_peak_parabolic


# ----------------------------------------------------------------------------
# Slow-time window and its figures of merit
# ----------------------------------------------------------------------------
def slow_time_weights(n_pulses: int, window=None) -> np.ndarray:
    """Slow-time window as an array of length ``n_pulses`` (None = rectangular)."""
    if window is None:
        return np.ones(n_pulses)
    if isinstance(window, (str, tuple)):
        return sp_signal.windows.get_window(window, n_pulses, fftbins=False)
    w = np.asarray(window, dtype=float)
    if w.shape != (n_pulses,):
        raise ValueError("window array must have one weight per pulse")
    return w


def doppler_peak_gain(n_pulses: int, window=None) -> float:
    """Amplitude gain of a tone at a bin centre: sum_m w[m]."""
    return float(np.sum(slow_time_weights(n_pulses, window)))


def doppler_noise_gain(n_pulses: int, window=None) -> float:
    """Noise power gain: sum_m w[m]^2."""
    return float(np.sum(slow_time_weights(n_pulses, window) ** 2))


def doppler_snr_gain(n_pulses: int, window=None) -> float:
    """SNR gain (linear) of the slow-time FFT at a bin centre: |sum w|^2 / sum w^2."""
    return doppler_peak_gain(n_pulses, window) ** 2 / doppler_noise_gain(n_pulses, window)


def doppler_mismatch_loss_db(n_pulses: int, window=None) -> float:
    """SNR loss of a slow-time window relative to rectangular [dB, <= 0]."""
    return 10.0 * np.log10(doppler_snr_gain(n_pulses, window) / n_pulses)


# ----------------------------------------------------------------------------
# Doppler FFT and axes
# ----------------------------------------------------------------------------
def doppler_fft(compressed: np.ndarray, window=None, nfft: int | None = None) -> np.ndarray:
    """FFT over the pulse axis (axis 0), centred so that 0 Hz is in the middle."""
    n_pulses = compressed.shape[0]
    w = slow_time_weights(n_pulses, window)
    spec = np.fft.fft(compressed * w[:, None], n=nfft, axis=0)
    return np.fft.fftshift(spec, axes=0)


def doppler_axis_hz(nfft: int, prf: float) -> np.ndarray:
    """Doppler frequency of each (shifted) row: (p - nfft/2) * PRF / nfft  [Hz]."""
    return (np.arange(nfft) - nfft // 2) * prf / nfft


def velocity_axis(nfft: int, prf: float, wavelength: float) -> np.ndarray:
    """Radial velocity of each (shifted) row: lambda f_D / 2  [m/s]."""
    return wavelength * doppler_axis_hz(nfft, prf) / 2.0


def range_doppler_map(
    data: np.ndarray,
    pulse: np.ndarray,
    range_window=None,
    doppler_window=None,
    nfft: int | None = None,
) -> tuple[np.ndarray, np.ndarray]:
    """Full chain: pulse compression, then slow-time FFT.

    Returns ``(rd, compressed)``: the complex range-Doppler map of shape
    ``(nfft, n_range)`` and the compressed matrix ``(n_pulses, n_range)``.
    """
    compressed = pulse_compress(data, pulse, range_window)
    return doppler_fft(compressed, doppler_window, nfft), compressed


def rd_noise_power(noise_power: float, pulse, range_window, doppler_window, n_pulses: int) -> float:
    """Noise power per cell of the range-Doppler map: sigma^2 * sum|c|^2 * sum w^2."""
    return noise_power * output_noise_gain(pulse, range_window) * doppler_noise_gain(n_pulses, doppler_window)


def rd_peak_power(amplitude: float, pulse, range_window, doppler_window, n_pulses: int) -> float:
    """Map power of a target of the given amplitude at a bin centre and exact range sample."""
    return (amplitude * peak_response(pulse, range_window) * doppler_peak_gain(n_pulses, doppler_window)) ** 2


# ----------------------------------------------------------------------------
# 2-D peaks (simple threshold detector; CFAR and ROC analysis are M5)
# ----------------------------------------------------------------------------
@dataclass(frozen=True)
class RDPeak:
    doppler_index: int    # row in the (shifted) map
    range_index: int      # column in the map
    snr_db: float         # |RD|^2 / noise power of the map


def find_rd_peaks(rd: np.ndarray, noise_power_rd: float, pfa: float = 1e-7) -> list[RDPeak]:
    """Cells above the threshold that are also local maxima of the 3x3 neighbourhood.

    Noise-only |RD|^2 is exponential with mean ``noise_power_rd``, so the per-cell
    threshold for a false alarm probability ``pfa`` is ``noise_power_rd * ln(1/pfa)``.
    The Doppler axis wraps around (it is periodic), the range axis does not.
    """
    if not 0.0 < pfa < 1.0:
        raise ValueError("pfa must be in (0, 1)")
    power = np.abs(rd) ** 2
    thr = noise_power_rd * np.log(1.0 / pfa)
    local_max = ndimage.maximum_filter(power, size=3, mode=("wrap", "nearest"))
    idx = np.argwhere((power == local_max) & (power > thr))
    peaks = [RDPeak(int(p), int(q), float(10 * np.log10(power[p, q] / noise_power_rd))) for p, q in idx]
    return sorted(peaks, key=lambda pk: (pk.range_index, pk.doppler_index))


# ----------------------------------------------------------------------------
# Estimates
# ----------------------------------------------------------------------------
def refine_doppler(
    z: np.ndarray, prf: float, window=None, nfft: int = 4096, f_guess: float | None = None
) -> float:
    """Doppler frequency [Hz] of the strongest tone in slow-time vector ``z``.

    Zero-pads the windowed FFT to ``nfft`` points and fits a parabola around the
    maximum. If ``f_guess`` is given, only the region within one coarse bin
    (PRF / len(z)) of it is searched.
    """
    n = z.size
    w = slow_time_weights(n, window)
    spec = np.fft.fft(z * w, n=nfft)
    mag = np.abs(spec)
    freqs = np.fft.fftfreq(nfft, d=1.0 / prf)
    if f_guess is not None:
        width = prf / n
        d = np.abs(((freqs - f_guess + prf / 2) % prf) - prf / 2)
        mag_search = np.where(d <= width, mag, -1.0)
    else:
        mag_search = mag
    j = int(np.argmax(mag_search))
    jm1, jp1 = (j - 1) % nfft, (j + 1) % nfft
    a, b, c = mag[jm1], mag[j], mag[jp1]
    denom = a - 2 * b + c
    delta = 0.0 if denom == 0 else 0.5 * (a - c) / denom
    f = freqs[j] + delta * prf / nfft
    return float((f + prf / 2) % prf - prf / 2)       # wrap to [-PRF/2, PRF/2)


@dataclass(frozen=True)
class TargetEstimate:
    range_m: float
    velocity_mps: float
    doppler_hz: float
    snr_db: float


def estimate_targets(
    rd: np.ndarray,
    compressed: np.ndarray,
    peaks: list[RDPeak],
    *,
    fs: float,
    prf: float,
    wavelength: float,
    chirp_rate: float,
    doppler_window=None,
    correct_coupling: bool = True,
    c: float = SPEED_OF_LIGHT,
) -> list[TargetEstimate]:
    """Range and velocity of each detected peak.

    * Doppler: zero-padded FFT of the slow-time vector of the peak's range cell.
    * Range: band-limited peak interpolation along the Doppler row of the map.
    * Optional correction of the LFM range-Doppler coupling: the compressed peak
      appears at tau - f_D / k, so f_D / k is added back (M3.7).
    """
    nfft_map = rd.shape[0]
    out = []
    for pk in peaks:
        f_coarse = (pk.doppler_index - nfft_map // 2) * prf / nfft_map
        f_d = refine_doppler(compressed[:, pk.range_index], prf, doppler_window, f_guess=f_coarse)
        q = refine_peak_fft(rd[pk.doppler_index], pk.range_index)
        tau = q / fs
        if correct_coupling:
            tau += f_d / chirp_rate
        out.append(TargetEstimate(c * tau / 2.0, wavelength * f_d / 2.0, f_d, pk.snr_db))
    return out
