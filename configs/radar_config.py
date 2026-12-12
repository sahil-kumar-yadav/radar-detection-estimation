"""Single source of truth for radar parameters.

Every module receives its parameters from a :class:`RadarConfig` instead of
hard-coding numbers. All values are *simulation* parameters.

Convention: SI units everywhere (Hz, s, m, m/s).
"""

from __future__ import annotations

from dataclasses import dataclass

# Speed of light, rounded to 3e8 m/s so that the textbook numbers used in the
# README (7.5 m, 30 km, 37.5 m/s) come out exactly.
SPEED_OF_LIGHT = 3.0e8


@dataclass(frozen=True)
class RadarConfig:
    """Monostatic pulse-Doppler radar using LFM pulses (complex baseband)."""

    carrier_freq: float = 10e9      # Hz
    bandwidth: float = 20e6         # Hz, LFM sweep width
    pulse_width: float = 10e-6      # s
    prf: float = 5e3                # Hz, pulse repetition frequency
    n_pulses: int = 64              # pulses per coherent processing interval
    fs: float = 40e6                # Hz, complex (IQ) sampling frequency
    seed: int = 0                   # random seed for reproducible simulations

    def __post_init__(self) -> None:
        for name in ("carrier_freq", "bandwidth", "pulse_width", "prf", "fs"):
            if getattr(self, name) <= 0:
                raise ValueError(f"{name} must be positive")
        if self.n_pulses < 1:
            raise ValueError("n_pulses must be at least 1")
        if self.fs < self.bandwidth:
            raise ValueError(
                "fs must be >= bandwidth for complex baseband sampling "
                f"(fs={self.fs:g}, bandwidth={self.bandwidth:g})"
            )
        if self.pulse_width >= self.pri:
            raise ValueError("pulse_width must be shorter than the PRI")
        for label, value in (("fs*pulse_width", self.fs * self.pulse_width),
                             ("fs/prf", self.fs / self.prf)):
            if abs(value - round(value)) > 1e-6:
                raise ValueError(f"{label} must be an integer number of samples, got {value}")

    # ----- basic derived quantities -------------------------------------
    @property
    def wavelength(self) -> float:
        """lambda = c / fc  [m]"""
        return SPEED_OF_LIGHT / self.carrier_freq

    @property
    def pri(self) -> float:
        """Pulse repetition interval, 1 / PRF  [s]"""
        return 1.0 / self.prf

    @property
    def chirp_rate(self) -> float:
        """LFM sweep rate k = B / T  [Hz/s]"""
        return self.bandwidth / self.pulse_width

    @property
    def time_bandwidth_product(self) -> float:
        """B * T  (dimensionless); the pulse compression ratio of an LFM pulse"""
        return self.bandwidth * self.pulse_width

    @property
    def duty_cycle(self) -> float:
        """T / PRI  (dimensionless)"""
        return self.pulse_width / self.pri

    @property
    def cpi(self) -> float:
        """Coherent processing interval, n_pulses * PRI  [s]"""
        return self.n_pulses * self.pri

    # ----- sampling ------------------------------------------------------
    @property
    def samples_per_pulse(self) -> int:
        return int(round(self.fs * self.pulse_width))

    @property
    def samples_per_pri(self) -> int:
        return int(round(self.fs / self.prf))

    # ----- performance limits -------------------------------------------
    @property
    def range_resolution(self) -> float:
        """c / (2B)  [m]"""
        return SPEED_OF_LIGHT / (2.0 * self.bandwidth)

    @property
    def max_unambiguous_range(self) -> float:
        """c / (2 PRF)  [m]"""
        return SPEED_OF_LIGHT / (2.0 * self.prf)

    @property
    def min_range(self) -> float:
        """Blind range c*T/2: while transmitting, the receiver cannot listen  [m]"""
        return SPEED_OF_LIGHT * self.pulse_width / 2.0

    @property
    def max_unambiguous_velocity(self) -> float:
        """lambda * PRF / 4  [m/s]"""
        return self.wavelength * self.prf / 4.0

    @property
    def doppler_resolution(self) -> float:
        """PRF / n_pulses  [Hz]"""
        return self.prf / self.n_pulses

    @property
    def velocity_resolution(self) -> float:
        """(lambda / 2) * PRF / n_pulses  [m/s]"""
        return self.wavelength * self.doppler_resolution / 2.0

    def summary(self) -> str:
        """Human-readable table of inputs and derived limits."""
        rows = [
            ("Carrier frequency", f"{self.carrier_freq / 1e9:g} GHz"),
            ("Wavelength", f"{self.wavelength:g} m"),
            ("Bandwidth", f"{self.bandwidth / 1e6:g} MHz"),
            ("Pulse width", f"{self.pulse_width * 1e6:g} us"),
            ("PRF / PRI", f"{self.prf / 1e3:g} kHz / {self.pri * 1e6:g} us"),
            ("Pulses per CPI", f"{self.n_pulses}"),
            ("Sampling frequency", f"{self.fs / 1e6:g} MHz"),
            ("Chirp rate k = B/T", f"{self.chirp_rate:.3e} Hz/s"),
            ("Time-bandwidth product", f"{self.time_bandwidth_product:g}"),
            ("Duty cycle", f"{self.duty_cycle * 100:g} %"),
            ("Samples per pulse / PRI", f"{self.samples_per_pulse} / {self.samples_per_pri}"),
            ("Range resolution", f"{self.range_resolution:g} m"),
            ("Max unambiguous range", f"{self.max_unambiguous_range / 1e3:g} km"),
            ("Blind range (c*T/2)", f"{self.min_range:g} m"),
            ("Max unambiguous velocity", f"+/- {self.max_unambiguous_velocity:g} m/s"),
            ("Velocity resolution", f"{self.velocity_resolution:.4g} m/s"),
            ("CPI duration", f"{self.cpi * 1e3:g} ms"),
        ]
        width = max(len(k) for k, _ in rows)
        return "\n".join(f"{k:<{width}} : {v}" for k, v in rows)


DEFAULT_CONFIG = RadarConfig()
