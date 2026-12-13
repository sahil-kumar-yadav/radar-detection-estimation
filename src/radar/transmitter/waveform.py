"""LFM (chirp) waveform and pulse-train generation, in complex baseband.

Notation (see README, Milestone 1):
    B   bandwidth [Hz]            T   pulse width [s]
    k   chirp rate = B / T [Hz/s] fs  sampling frequency [Hz]
    s(t) = exp(j * pi * k * t^2),  -T/2 <= t < T/2
"""

from __future__ import annotations

import numpy as np


def lfm_chirp(
    bandwidth: float,
    pulse_width: float,
    fs: float,
    up: bool = True,
    amplitude: float = 1.0,
) -> tuple[np.ndarray, np.ndarray]:
    """Generate one complex baseband LFM pulse centred on t = 0.

    The instantaneous frequency sweeps linearly from -B/2 to +B/2 (up-chirp)
    or from +B/2 to -B/2 (down-chirp).

    Returns
    -------
    t : ndarray, shape (N,)   sample times in seconds, N = fs * pulse_width
    s : ndarray, shape (N,)   complex samples, |s| = amplitude
    """
    if bandwidth <= 0 or pulse_width <= 0 or fs <= 0:
        raise ValueError("bandwidth, pulse_width and fs must be positive")
    if fs < bandwidth:
        raise ValueError("fs must be >= bandwidth (complex baseband Nyquist)")
    n_float = fs * pulse_width
    n = int(round(n_float))
    if n < 1 or abs(n_float - n) > 1e-6:
        raise ValueError(f"fs * pulse_width must be an integer, got {n_float}")

    k = bandwidth / pulse_width
    if not up:
        k = -k
    t = np.arange(n) / fs - pulse_width / 2.0
    s = amplitude * np.exp(1j * np.pi * k * t**2)
    return t, s


def lfm_pulse_at(
    u: np.ndarray,
    bandwidth: float,
    pulse_width: float,
    up: bool = True,
    amplitude: float = 1.0,
) -> np.ndarray:
    """Evaluate the LFM pulse at arbitrary times ``u`` measured from the pulse start.

    The pulse occupies 0 <= u < T and equals ``lfm_chirp`` sample for sample when
    u = n / fs. Because the chirp is an analytic formula, a *fractional* delay
    is exact: evaluate at ``u = t - tau`` for any real ``tau`` (no interpolation).
    Outside the pulse the value is 0.
    """
    u = np.asarray(u, dtype=float)
    k = bandwidth / pulse_width
    if not up:
        k = -k
    eps = 1e-12  # s; guards the pulse edges against floating-point round-off
    inside = (u >= -eps) & (u < pulse_width - eps)
    s = amplitude * np.exp(1j * np.pi * k * (u - pulse_width / 2.0) ** 2)
    return np.where(inside, s, 0.0)


def instantaneous_frequency(s: np.ndarray, fs: float) -> np.ndarray:
    """Instantaneous frequency of a complex signal from its unwrapped phase.

    Uses the phase difference between consecutive samples, so the result has
    N-1 values, each located half-way between two samples.
    """
    phase = np.unwrap(np.angle(s))
    return np.diff(phase) * fs / (2.0 * np.pi)


def single_pulse_in_pri(pulse: np.ndarray, samples_per_pri: int) -> np.ndarray:
    """Place one pulse at the start of a PRI-long vector, zeros elsewhere.

    The zeros are the receive window: the radar is silent after the pulse.
    """
    if pulse.size > samples_per_pri:
        raise ValueError("pulse is longer than the PRI")
    out = np.zeros(samples_per_pri, dtype=complex)
    out[: pulse.size] = pulse
    return out


def pulse_train(pulse: np.ndarray, pri: float, n_pulses: int, fs: float) -> np.ndarray:
    """Coherent pulse train as a (slow-time x fast-time) matrix.

    Row m is the m-th PRI (slow-time index), column n is the sample inside
    the PRI (fast-time index). Every row holds an identical copy of the pulse
    followed by zeros. ``train.ravel()`` gives the continuous transmit stream.
    """
    if n_pulses < 1:
        raise ValueError("n_pulses must be at least 1")
    spp_float = pri * fs
    samples_per_pri = int(round(spp_float))
    if abs(spp_float - samples_per_pri) > 1e-6:
        raise ValueError(f"pri * fs must be an integer, got {spp_float}")
    row = single_pulse_in_pri(pulse, samples_per_pri)
    return np.tile(row, (n_pulses, 1))


def power_spectrum_db(
    s: np.ndarray, fs: float, nfft: int | None = None
) -> tuple[np.ndarray, np.ndarray]:
    """Zero-padded power spectrum in dB, normalised to a 0 dB peak.

    Returns (frequency axis in Hz, centred around 0, and power in dB).
    """
    nfft = nfft or int(2 ** np.ceil(np.log2(8 * s.size)))
    spec = np.fft.fftshift(np.fft.fft(s, nfft))
    power = np.abs(spec) ** 2
    power_db = 10.0 * np.log10(power / power.max() + 1e-30)
    freqs = np.fft.fftshift(np.fft.fftfreq(nfft, d=1.0 / fs))
    return freqs, power_db


def occupied_bandwidth(s: np.ndarray, fs: float, fraction: float = 0.99) -> float:
    """Width of the centred frequency band that holds ``fraction`` of the energy."""
    if not 0.0 < fraction < 1.0:
        raise ValueError("fraction must be in (0, 1)")
    nfft = int(2 ** np.ceil(np.log2(8 * s.size)))
    power = np.abs(np.fft.fftshift(np.fft.fft(s, nfft))) ** 2
    freqs = np.fft.fftshift(np.fft.fftfreq(nfft, d=1.0 / fs))
    cum = np.cumsum(power) / power.sum()
    lo = (1.0 - fraction) / 2.0
    hi = 1.0 - lo
    f_lo = freqs[np.searchsorted(cum, lo)]
    f_hi = freqs[np.searchsorted(cum, hi)]
    return float(f_hi - f_lo)
