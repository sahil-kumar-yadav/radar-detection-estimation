"""Ready-made simulation scenarios.

A scenario is a set of targets plus a receiver noise power. Amplitudes are in
sqrt(W), so ``amplitude**2`` is the echo power per sample and
``amplitude**2 / noise_power`` is the per-sample input SNR.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from configs.radar_config import DEFAULT_CONFIG, RadarConfig
from radar.channel.noise import snr_db, thermal_noise_power
from radar.channel.propagation import radar_equation_power
from radar.target.target_model import Target

# (range [m], radial velocity [m/s]); the README demonstration scenario
DEMO_GEOMETRY = ((2000.0, 15.0), (5000.0, -8.0), (8000.0, 25.0))


@dataclass(frozen=True)
class Scenario:
    name: str
    targets: tuple[Target, ...]
    noise_power: float   # W per complex sample

    @property
    def target_snrs_db(self) -> tuple[float, ...]:
        """Per-sample input SNR of each target [dB]."""
        return tuple(float(snr_db(t.amplitude**2, self.noise_power)) for t in self.targets)


def radar_equation_scenario(
    cfg: RadarConfig = DEFAULT_CONFIG,
    geometry=DEMO_GEOMETRY,
    tx_power_w: float = 1e3,
    antenna_gain_db: float = 30.0,
    rcs_m2: float = 1.0,
    noise_figure_db: float = 5.0,
    phases=None,
) -> Scenario:
    """Echo amplitudes from the radar equation, noise from kTBF (B = fs).

    The numbers are illustrative simulation parameters. Noise is white over the
    whole sampling band, so the noise bandwidth is the sampling frequency.
    """
    gain = 10.0 ** (antenna_gain_db / 10.0)
    noise = thermal_noise_power(cfg.fs, noise_figure_db)
    phases = phases if phases is not None else np.linspace(0.3, 0.3 * len(geometry), len(geometry))
    targets = []
    for (r, v), ph in zip(geometry, phases):
        p_rx = float(radar_equation_power(tx_power_w, gain, cfg.wavelength, rcs_m2, r))
        targets.append(Target(range_m=r, velocity_mps=v, amplitude=float(np.sqrt(p_rx)), phase_rad=float(ph)))
    return Scenario("demo, radar equation", tuple(targets), noise)


def snr_scenario(snr_db_per_target, geometry=DEMO_GEOMETRY, noise_power: float = 1.0) -> Scenario:
    """Choose each target's per-sample SNR directly (noise power is 1 W by default)."""
    snrs = np.broadcast_to(np.asarray(snr_db_per_target, dtype=float), (len(geometry),))
    targets = tuple(
        Target(range_m=r, velocity_mps=v, amplitude=float(np.sqrt(noise_power * 10.0 ** (s / 10.0))),
               phase_rad=0.3 * (i + 1))
        for i, ((r, v), s) in enumerate(zip(geometry, snrs))
    )
    return Scenario(f"demo, SNR {[float(x) for x in np.round(snrs, 1)]} dB", targets, noise_power)
