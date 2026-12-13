"""Target model: geometry, Doppler sign convention, validation."""

import cmath

import pytest

from configs.radar_config import DEFAULT_CONFIG as cfg
from radar.target import Target


def test_alpha_has_requested_magnitude_and_phase():
    t = Target(range_m=1000, amplitude=2.0, phase_rad=0.7)
    assert abs(t.alpha) == pytest.approx(2.0)
    assert cmath.phase(t.alpha) == pytest.approx(0.7)


def test_range_changes_linearly_with_time():
    t = Target(range_m=2000, velocity_mps=15)
    assert t.range_at(0.0) == 2000
    assert t.range_at(1.0) == pytest.approx(1985.0)        # approaching: range decreases


def test_receding_target_range_grows():
    assert Target(range_m=5000, velocity_mps=-8).range_at(2.0) == pytest.approx(5016.0)


def test_doppler_sign_and_value():
    assert Target(2000, 15).doppler_hz(cfg.wavelength) == pytest.approx(1000.0)
    assert Target(5000, -8).doppler_hz(cfg.wavelength) == pytest.approx(-533.3333333)
    assert Target(5000, 0).doppler_hz(cfg.wavelength) == 0.0


def test_invalid_targets_rejected():
    with pytest.raises(ValueError):
        Target(range_m=0)
    with pytest.raises(ValueError):
        Target(range_m=-5)
    with pytest.raises(ValueError):
        Target(range_m=100, amplitude=-1)


def test_target_is_immutable():
    with pytest.raises(Exception):
        Target(100).range_m = 5  # type: ignore[misc]
