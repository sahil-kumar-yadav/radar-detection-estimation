"""Range processing: range axis, peak refinement and simple range estimates.

The thresholding here is the simplest possible detector (a fixed threshold on
|y|^2 for known noise power). Proper detectors, ROC analysis and CFAR are the
topic of Milestone 5; maximum-likelihood range estimation is Milestone 6.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from scipy import signal as sp_signal

from radar.constants import SPEED_OF_LIGHT


def range_axis(n_samples: int, fs: float, c: float = SPEED_OF_LIGHT) -> np.ndarray:
    """Range [m] of fast-time sample n: R = c n / (2 fs)."""
    return c * np.arange(n_samples) / (2.0 * fs)


def refine_peak_parabolic(mag: np.ndarray, i: int) -> float:
    """Sub-sample peak position from a parabola through |y| at i-1, i, i+1."""
    a, b, c = mag[i - 1], mag[i], mag[i + 1]
    denom = a - 2.0 * b + c
    if denom == 0:
        return float(i)
    return float(i + 0.5 * (a - c) / denom)


def interpolate_fft(y: np.ndarray, upsample: int = 32) -> np.ndarray:
    """Band-limited interpolation of a complex row by zero-padding its FFT.

    The compressed output is band-limited (its spectrum is |S(f)|^2, zero outside
    +/- B/2) and sampled above the Nyquist rate, so this interpolation is exact.
    The row is treated as periodic, so keep echoes away from the row edges.
    """
    n = y.size
    spec = np.fft.fft(y)
    up = np.zeros(n * upsample, dtype=complex)
    half = n // 2
    up[:half] = spec[:half]
    up[-half:] = spec[-half:]
    return np.fft.ifft(up) * upsample


def refine_peak_fft(y: np.ndarray, i: int, upsample: int = 32) -> float:
    """Sub-sample peak position of a band-limited complex row ``y``.

    Upsamples with :func:`interpolate_fft`, then fits a parabola to the upsampled
    magnitude to remove the remaining grid error.
    """
    mag = np.abs(interpolate_fft(y, upsample))
    centre = i * upsample
    lo, hi = max(centre - upsample, 1), min(centre + upsample, mag.size - 2)
    j = lo + int(np.argmax(mag[lo : hi + 1]))
    return refine_peak_parabolic(mag, j) / upsample


def power_threshold(noise_power_out: float, pfa: float) -> float:
    """Threshold on |y|^2 giving per-cell false alarm probability ``pfa``.

    Noise-only |y|^2 is exponential with mean ``noise_power_out``, so
    P(|y|^2 > g) = exp(-g / noise_power_out)  =>  g = noise_power_out * ln(1/pfa).
    """
    if not 0.0 < pfa < 1.0:
        raise ValueError("pfa must be in (0, 1)")
    return noise_power_out * np.log(1.0 / pfa)


@dataclass(frozen=True)
class RangeEstimate:
    index: int           # integer peak sample
    index_refined: float # sub-sample peak position
    delay_s: float
    range_m: float
    peak_snr_db: float   # |y_peak|^2 / output noise power


def estimate_ranges(
    y_row: np.ndarray,
    fs: float,
    noise_power_out: float,
    pfa: float = 1e-6,
    min_separation: int = 2,
    refine: str = "fft",
    c: float = SPEED_OF_LIGHT,
) -> list[RangeEstimate]:
    """Find peaks of a compressed row above the threshold and convert to range.

    ``min_separation`` (samples) stops one mainlobe from being reported twice.
    ``refine`` is "fft", "parabolic" or "none".
    """
    mag = np.abs(y_row)
    thr = power_threshold(noise_power_out, pfa)
    peaks, _ = sp_signal.find_peaks(mag, height=np.sqrt(thr), distance=min_separation)
    out = []
    for i in peaks:
        if refine == "fft":
            ir = refine_peak_fft(y_row, int(i))
        elif refine == "parabolic" and 0 < i < mag.size - 1:
            ir = refine_peak_parabolic(mag, int(i))
        else:
            ir = float(i)
        delay = ir / fs
        out.append(RangeEstimate(int(i), ir, delay, c * delay / 2.0,
                                 float(10 * np.log10(mag[i] ** 2 / noise_power_out))))
    return out
