"""Channel: delay, Doppler, attenuation, echo simulator and receiver noise."""

import numpy as np
import pytest

from configs.radar_config import DEFAULT_CONFIG as cfg
from configs.scenarios import DEMO_GEOMETRY, radar_equation_scenario, snr_scenario
from radar.channel import (
    add_awgn,
    complex_awgn,
    delay_to_range,
    demodulate_target_echo,
    doppler_shift,
    doppler_to_velocity,
    noise_power_for_snr,
    radar_equation_power,
    simulate_echoes,
    simulate_observation,
    thermal_noise_power,
    two_way_amplitude_factor,
    two_way_delay,
)
from radar.target import Target
from radar.transmitter import lfm_chirp, lfm_pulse_at


def pulse_fn(u):
    return lfm_pulse_at(u, cfg.bandwidth, cfg.pulse_width)


def echoes(targets, n_pulses=cfg.n_pulses):
    return simulate_echoes(pulse_fn, cfg.pulse_width, targets, cfg.fs, cfg.pri, n_pulses, cfg.wavelength)


# --------------------------------------------------------------- basic relations
def test_delay_and_range_are_inverses():
    assert two_way_delay(3000.0) == pytest.approx(20e-6)
    assert delay_to_range(20e-6) == pytest.approx(3000.0)


def test_doppler_and_velocity_are_inverses():
    assert doppler_shift(15.0, cfg.wavelength) == pytest.approx(1000.0)
    assert doppler_to_velocity(1000.0, cfg.wavelength) == pytest.approx(15.0)
    assert doppler_to_velocity(doppler_shift(-8.0, cfg.wavelength), cfg.wavelength) == pytest.approx(-8.0)


def test_lfm_pulse_at_matches_sampled_chirp():
    _, s = lfm_chirp(cfg.bandwidth, cfg.pulse_width, cfg.fs)
    u = np.arange(cfg.samples_per_pulse) / cfg.fs
    np.testing.assert_allclose(lfm_pulse_at(u, cfg.bandwidth, cfg.pulse_width), s, atol=1e-9)
    assert lfm_pulse_at(np.array([-1e-6, cfg.pulse_width + 1e-6]), cfg.bandwidth, cfg.pulse_width).tolist() == [0, 0]


# --------------------------------------------------------------- attenuation
def test_radar_equation_follows_inverse_fourth_power():
    p1 = radar_equation_power(1e3, 1000.0, cfg.wavelength, 1.0, 2000.0)
    p2 = radar_equation_power(1e3, 1000.0, cfg.wavelength, 1.0, 4000.0)
    assert 10 * np.log10(p1 / p2) == pytest.approx(12.0412, abs=1e-3)   # 40 log10(2)


def test_radar_equation_value():
    # Pt G^2 lambda^2 sigma / ((4 pi)^3 R^4) for 1 kW, 30 dB, 0.03 m, 1 m^2, 5 km
    expected = 1e3 * 1e6 * 9e-4 * 1.0 / ((4 * np.pi) ** 3 * 5000.0**4)
    assert radar_equation_power(1e3, 1000.0, 0.03, 1.0, 5000.0) == pytest.approx(expected)
    assert expected == pytest.approx(7.2566e-13, rel=1e-3)


def test_amplitude_factor_is_two_way_inverse_square():
    assert two_way_amplitude_factor(5000.0, 2000.0) == pytest.approx(0.16)
    # amplitude^2 ratio equals the radar-equation power ratio
    p_ratio = radar_equation_power(1, 1, 0.03, 1, 5000.0) / radar_equation_power(1, 1, 0.03, 1, 2000.0)
    assert two_way_amplitude_factor(5000.0, 2000.0) ** 2 == pytest.approx(p_ratio)


# --------------------------------------------------------------- echo simulator
def test_static_echo_position_and_amplitude():
    x = echoes([Target(3000.0, 0.0, amplitude=2.0)])
    assert x.shape == (cfg.n_pulses, cfg.samples_per_pri)
    nz = np.nonzero(x[0])[0]
    assert nz[0] == 800 and nz[-1] == 1199                 # 20 us * 40 MHz = 800
    np.testing.assert_allclose(np.abs(x[0, nz]), 2.0, atol=1e-9)
    assert np.all(x[:, :800] == 0) and np.all(x[:, 1200:] == 0)


def test_reflection_phase_is_applied():
    x = echoes([Target(3000.0, 0.0, amplitude=1.0, phase_rad=0.7)], n_pulses=1)
    assert np.angle(x[0, 800]) == pytest.approx(0.7, abs=1e-6)


def test_echo_has_the_transmitted_waveform_shape():
    _, s = lfm_chirp(cfg.bandwidth, cfg.pulse_width, cfg.fs)
    x = echoes([Target(3000.0, 0.0, amplitude=1.0)], n_pulses=1)
    np.testing.assert_allclose(x[0, 800:1200], s, atol=1e-9)


def test_fractional_delay_keeps_energy():
    # 3001.5 m -> delay is not a whole number of samples
    x = echoes([Target(3001.5, 0.0, amplitude=1.0)], n_pulses=1)
    energy = np.sum(np.abs(x) ** 2)
    assert energy == pytest.approx(cfg.samples_per_pulse, abs=1.0)


def test_echoes_add_linearly():
    a = Target(2000.0, 15.0, 1.0, 0.3)
    b = Target(5000.0, -8.0, 0.4, 0.9)
    np.testing.assert_allclose(echoes([a, b]), echoes([a]) + echoes([b]), atol=1e-12)


def test_doppler_phase_progression_matches_theory():
    # v = 9.375 m/s -> f_D = 625 Hz = exactly 8 Doppler bins (PRF / 64 = 78.125 Hz)
    tg = Target(3000.0, 9.375, 1.0, 0.4)
    z = demodulate_target_echo(echoes([tg]), tg, pulse_fn, cfg.pulse_width, cfg.fs, cfg.pri)
    slope = np.polyfit(np.arange(z.size), np.unwrap(np.angle(z)), 1)[0]
    assert slope / (2 * np.pi * cfg.pri) == pytest.approx(625.0, abs=0.01)
    assert np.argmax(np.abs(np.fft.fft(z))) == 8
    assert np.ptp(np.abs(z)) < 1e-9                         # magnitude stays constant


@pytest.mark.parametrize("v", [-25.0, -8.0, 0.0, 15.0, 25.0])
def test_recovered_doppler_equals_two_v_over_lambda(v):
    tg = Target(3000.0, v, 1.0)
    z = demodulate_target_echo(echoes([tg]), tg, pulse_fn, cfg.pulse_width, cfg.fs, cfg.pri)
    f_est = np.polyfit(np.arange(z.size), np.unwrap(np.angle(z)), 1)[0] / (2 * np.pi * cfg.pri)
    assert f_est == pytest.approx(2 * v / cfg.wavelength, abs=0.05)


def test_negative_velocity_gives_negative_doppler_bin():
    tg = Target(3000.0, -9.375, 1.0)
    z = demodulate_target_echo(echoes([tg]), tg, pulse_fn, cfg.pulse_width, cfg.fs, cfg.pri)
    assert np.argmax(np.abs(np.fft.fft(z))) == cfg.n_pulses - 8


def test_range_migration_over_cpi_is_far_below_one_resolution_cell():
    # fastest demo target: 25 m/s over a 12.8 ms CPI
    assert 25.0 * cfg.cpi == pytest.approx(0.32)
    assert 25.0 * cfg.cpi < 0.05 * cfg.range_resolution


def test_range_ambiguity_wraps_into_next_pri():
    # 35 km > R_max = 30 km: echo of pulse 0 arrives during PRI 1 at 33.33 us
    x = echoes([Target(35_000.0, 0.0, 1.0)])
    assert np.all(x[0] == 0)                                # nothing in the first PRI
    first = np.nonzero(x[1])[0][0]
    assert first == 1334                                    # ceil(33.33 us * 40 MHz)
    apparent_range = delay_to_range(first / cfg.fs)
    c_per_sample = delay_to_range(1 / cfg.fs)               # 3.75 m
    assert apparent_range == pytest.approx(5000.0, abs=c_per_sample)   # within one range sample


def test_target_crossing_zero_range_raises():
    with pytest.raises(ValueError):
        echoes([Target(10.0, 1000.0, 1.0)])


# --------------------------------------------------------------- noise
@pytest.fixture(scope="module")
def big_noise():
    return complex_awgn(1_000_000, 4.0, rng=123)


def test_noise_power_is_calibrated(big_noise):
    assert np.mean(np.abs(big_noise) ** 2) == pytest.approx(4.0, rel=0.01)


def test_noise_is_circularly_symmetric(big_noise):
    var_i, var_q = np.var(big_noise.real), np.var(big_noise.imag)
    assert var_i == pytest.approx(2.0, rel=0.01)           # sigma^2 / 2 each
    assert var_q == pytest.approx(2.0, rel=0.01)
    assert abs(np.mean(big_noise.real * big_noise.imag)) < 0.02   # I and Q uncorrelated
    assert abs(np.mean(big_noise**2)) < 0.02                      # pseudo-variance E[n^2] = 0
    assert abs(np.mean(big_noise)) < 0.01


def test_noise_power_is_exponentially_distributed(big_noise):
    # P(|n|^2 > sigma^2 * ln(1/p)) = p
    for p in (0.1, 0.01):
        thr = 4.0 * np.log(1 / p)
        assert np.mean(np.abs(big_noise) ** 2 > thr) == pytest.approx(p, rel=0.05)


def test_noise_is_reproducible_and_seed_dependent():
    a, b, c = complex_awgn(100, 1.0, 7), complex_awgn(100, 1.0, 7), complex_awgn(100, 1.0, 8)
    np.testing.assert_array_equal(a, b)
    assert not np.allclose(a, c)


def test_add_awgn_does_not_modify_input_and_zero_noise_is_identity():
    x = np.ones((4, 4), dtype=complex)
    y = add_awgn(x, 0.5, rng=1)
    np.testing.assert_array_equal(x, np.ones((4, 4)))
    assert not np.allclose(y, x)
    np.testing.assert_array_equal(add_awgn(x, 0.0, rng=1), x)


def test_negative_noise_power_rejected():
    with pytest.raises(ValueError):
        complex_awgn(10, -1.0)


def test_requested_snr_is_achieved():
    tg = Target(3000.0, 0.0, amplitude=3.0)
    sigma2 = noise_power_for_snr(3.0**2, 10.0)
    assert sigma2 == pytest.approx(0.9)
    obs = simulate_observation(cfg, [tg], sigma2, rng=5)
    measured_noise = np.mean(np.abs(obs.noisy - obs.clean) ** 2)
    assert 10 * np.log10(9.0 / measured_noise) == pytest.approx(10.0, abs=0.05)


def test_thermal_noise_floor_is_minus_174_dbm_per_hz():
    p = thermal_noise_power(1.0, 0.0)
    assert 10 * np.log10(p / 1e-3) == pytest.approx(-173.98, abs=0.01)
    # noise figure adds directly in dB
    assert 10 * np.log10(thermal_noise_power(1e6, 5.0) / thermal_noise_power(1e6, 0.0)) == pytest.approx(5.0)


# --------------------------------------------------------------- scenarios / observation
def test_radar_equation_scenario_snr_falls_with_range():
    sc = radar_equation_scenario()
    snrs = sc.target_snrs_db
    assert snrs[0] > snrs[1] > snrs[2]
    assert snrs[0] - snrs[1] == pytest.approx(40 * np.log10(5000 / 2000), abs=1e-6)   # 15.92 dB
    assert sc.noise_power == pytest.approx(thermal_noise_power(cfg.fs, 5.0))
    assert len(sc.targets) == len(DEMO_GEOMETRY) == 3


def test_snr_scenario_hits_requested_snr():
    sc = snr_scenario([20.0, 10.0, 0.0])
    np.testing.assert_allclose(sc.target_snrs_db, [20.0, 10.0, 0.0], atol=1e-9)


def test_observation_shapes_and_reproducibility():
    sc = snr_scenario(10.0)
    o1 = simulate_observation(cfg, sc.targets, sc.noise_power)
    o2 = simulate_observation(cfg, sc.targets, sc.noise_power)
    assert o1.clean.shape == o1.noisy.shape == (64, 8000)
    np.testing.assert_array_equal(o1.noisy, o2.noisy)       # same cfg.seed
    assert not np.allclose(o1.noisy, o1.clean)
