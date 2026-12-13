"""End-to-end synthetic observation: transmitter + targets + channel + noise."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

import numpy as np

from radar.channel.noise import add_awgn, get_rng
from radar.channel.propagation import simulate_echoes
from radar.target.target_model import Target
from radar.transmitter.waveform import lfm_pulse_at


@dataclass(frozen=True)
class RadarObservation:
    """One coherent processing interval of synthetic radar data."""

    clean: np.ndarray            # (n_pulses, samples_per_pri) noise-free echoes
    noisy: np.ndarray            # clean + complex AWGN
    targets: tuple[Target, ...]
    noise_power: float           # sigma^2 per complex sample


def simulate_observation(cfg, targets: Sequence[Target], noise_power: float, rng=None) -> RadarObservation:
    """Simulate one CPI for a monostatic pulse-Doppler radar using LFM pulses.

    ``cfg`` is a ``RadarConfig`` (any object with the same attributes works).
    """
    def pulse_fn(u):
        return lfm_pulse_at(u, cfg.bandwidth, cfg.pulse_width)

    clean = simulate_echoes(
        pulse_fn, cfg.pulse_width, targets, cfg.fs, cfg.pri, cfg.n_pulses, cfg.wavelength
    )
    gen = get_rng(cfg.seed if rng is None else rng)
    noisy = add_awgn(clean, noise_power, gen)
    return RadarObservation(clean, noisy, tuple(targets), noise_power)
