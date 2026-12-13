"""Radar channel: propagation, receiver noise and the end-to-end simulator."""

from .noise import add_awgn, complex_awgn, noise_power_for_snr, snr_db, thermal_noise_power
from .propagation import (
    delay_to_range,
    demodulate_target_echo,
    doppler_shift,
    doppler_to_velocity,
    radar_equation_power,
    simulate_echoes,
    two_way_amplitude_factor,
    two_way_delay,
)
from .simulator import RadarObservation, simulate_observation

__all__ = [
    "RadarObservation",
    "add_awgn",
    "complex_awgn",
    "delay_to_range",
    "demodulate_target_echo",
    "doppler_shift",
    "doppler_to_velocity",
    "noise_power_for_snr",
    "radar_equation_power",
    "simulate_echoes",
    "simulate_observation",
    "snr_db",
    "thermal_noise_power",
    "two_way_amplitude_factor",
    "two_way_delay",
]
