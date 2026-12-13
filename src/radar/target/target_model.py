"""Point target with constant radial velocity.

Sign convention (used everywhere in this project):
    velocity_mps > 0  ->  target is APPROACHING (range decreasing) -> positive Doppler
    velocity_mps < 0  ->  target is RECEDING    (range increasing) -> negative Doppler
"""

from __future__ import annotations

import cmath
from dataclasses import dataclass


@dataclass(frozen=True)
class Target:
    """A point scatterer.

    Attributes
    ----------
    range_m        range at t = 0, i.e. when the first pulse is transmitted [m]
    velocity_mps   radial velocity, positive = approaching [m/s]
    amplitude      echo amplitude at the receiver, sqrt(power in W) when the
                   simulation is in physical units; any consistent unit otherwise
    phase_rad      initial phase of the complex reflection coefficient [rad]
    """

    range_m: float
    velocity_mps: float = 0.0
    amplitude: float = 1.0
    phase_rad: float = 0.0

    def __post_init__(self) -> None:
        if self.range_m <= 0:
            raise ValueError("range_m must be positive")
        if self.amplitude < 0:
            raise ValueError("amplitude must be non-negative")

    @property
    def alpha(self) -> complex:
        """Complex reflection coefficient alpha = amplitude * exp(j * phase)."""
        return self.amplitude * cmath.exp(1j * self.phase_rad)

    def range_at(self, t: float) -> float:
        """Range at time t [s]: R(t) = R0 - v t."""
        return self.range_m - self.velocity_mps * t

    def doppler_hz(self, wavelength: float) -> float:
        """Doppler frequency f_D = 2 v / lambda [Hz]."""
        return 2.0 * self.velocity_mps / wavelength
