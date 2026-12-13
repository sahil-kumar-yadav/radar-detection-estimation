"""Receiver noise: thermal noise power and complex additive white Gaussian noise.

Complex AWGN n ~ CN(0, sigma^2): real and imaginary parts are independent
N(0, sigma^2 / 2), so E|n|^2 = sigma^2 and |n|^2 / sigma^2 ~ Exp(1).
"""

from __future__ import annotations

import numpy as np

from radar.constants import BOLTZMANN, T0_KELVIN


def thermal_noise_power(
    bandwidth_hz: float, noise_figure_db: float = 0.0, temperature_k: float = T0_KELVIN
) -> float:
    """P_n = k T B F  [W]"""
    return BOLTZMANN * temperature_k * bandwidth_hz * 10.0 ** (noise_figure_db / 10.0)


def snr_db(signal_power: float, noise_power: float) -> float:
    """10 log10(signal_power / noise_power)"""
    return 10.0 * np.log10(signal_power / noise_power)


def noise_power_for_snr(signal_power: float, snr_db_value: float) -> float:
    """Noise power sigma^2 that gives the requested SNR for a given signal power."""
    return signal_power / 10.0 ** (snr_db_value / 10.0)


def get_rng(rng=None) -> np.random.Generator:
    """Accept a Generator, an integer seed or None."""
    if isinstance(rng, np.random.Generator):
        return rng
    return np.random.default_rng(rng)


def complex_awgn(shape, noise_power: float, rng=None) -> np.ndarray:
    """Circularly symmetric complex Gaussian noise with E|n|^2 = noise_power."""
    if noise_power < 0:
        raise ValueError("noise_power must be non-negative")
    gen = get_rng(rng)
    scale = np.sqrt(noise_power / 2.0)
    return scale * (gen.standard_normal(shape) + 1j * gen.standard_normal(shape))


def add_awgn(x: np.ndarray, noise_power: float, rng=None) -> np.ndarray:
    """Return x plus complex AWGN of power ``noise_power`` (x is not modified)."""
    return x + complex_awgn(x.shape, noise_power, rng)
