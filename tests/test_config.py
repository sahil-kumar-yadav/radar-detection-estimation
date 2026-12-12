"""Validate the derived radar limits against the hand calculations in the README."""

import pytest

from configs.radar_config import DEFAULT_CONFIG, RadarConfig


def test_wavelength():
    assert DEFAULT_CONFIG.wavelength == pytest.approx(0.03)


def test_range_resolution_is_7_5_m():
    assert DEFAULT_CONFIG.range_resolution == pytest.approx(7.5)


def test_max_unambiguous_range_is_30_km():
    assert DEFAULT_CONFIG.max_unambiguous_range == pytest.approx(30_000.0)


def test_max_unambiguous_velocity_is_37_5_ms():
    assert DEFAULT_CONFIG.max_unambiguous_velocity == pytest.approx(37.5)


def test_sample_counts():
    assert DEFAULT_CONFIG.samples_per_pulse == 400
    assert DEFAULT_CONFIG.samples_per_pri == 8000


def test_chirp_rate_and_tbp():
    assert DEFAULT_CONFIG.chirp_rate == pytest.approx(2e12)
    assert DEFAULT_CONFIG.time_bandwidth_product == pytest.approx(200.0)


def test_blind_range_and_duty_cycle():
    assert DEFAULT_CONFIG.min_range == pytest.approx(1500.0)
    assert DEFAULT_CONFIG.duty_cycle == pytest.approx(0.05)


def test_velocity_resolution():
    # (lambda/2) * PRF / N = 0.015 * 5000 / 64
    assert DEFAULT_CONFIG.velocity_resolution == pytest.approx(1.171875)


def test_sampling_below_bandwidth_is_rejected():
    with pytest.raises(ValueError):
        RadarConfig(fs=10e6, bandwidth=20e6)


def test_pulse_longer_than_pri_is_rejected():
    with pytest.raises(ValueError):
        RadarConfig(pulse_width=300e-6)


def test_non_integer_samples_are_rejected():
    with pytest.raises(ValueError):
        RadarConfig(fs=40e6 + 1.0)


def test_config_is_immutable():
    with pytest.raises(Exception):
        DEFAULT_CONFIG.bandwidth = 1.0  # type: ignore[misc]
