"""Matched filter, pulse compression, resolution, windowing and range estimation."""

import numpy as np
import pytest
from scipy import signal as sp_signal

from configs.radar_config import DEFAULT_CONFIG as cfg
from configs.scenarios import radar_equation_scenario
from radar.channel import complex_awgn, simulate_echoes, simulate_observation
from radar.constants import SPEED_OF_LIGHT
from radar.receiver import (
    estimate_ranges,
    interpolate_fft,
    matched_filter,
    matched_filter_taps,
    mismatch_loss_db,
    output_noise_gain,
    output_snr_gain,
    peak_response,
    power_threshold,
    pulse_compress,
    range_axis,
    refine_peak_fft,
    refine_peak_parabolic,
)
from radar.target import Target
from radar.transmitter import lfm_chirp, lfm_pulse_at

N = cfg.samples_per_pulse
_, PULSE = lfm_chirp(cfg.bandwidth, cfg.pulse_width, cfg.fs)
M_PER_SAMPLE = SPEED_OF_LIGHT / (2 * cfg.fs)   # 3.75 m


def pulse_fn(u):
    return lfm_pulse_at(u, cfg.bandwidth, cfg.pulse_width)


def echoes(targets, n_pulses=1):
    return simulate_echoes(pulse_fn, cfg.pulse_width, targets, cfg.fs, cfg.pri, n_pulses, cfg.wavelength)


# --------------------------------------------------------------- the filter itself
def test_taps_are_time_reversed_conjugate_pulse():
    np.testing.assert_allclose(matched_filter_taps(PULSE), np.conj(PULSE[::-1]))


def test_peak_is_at_echo_start_and_equals_N_times_amplitude():
    y = pulse_compress(echoes([Target(3000.0, 0.0, amplitude=3.0)]), PULSE)
    assert y.shape == (1, cfg.samples_per_pri)
    i = int(np.argmax(np.abs(y[0])))
    assert i == 800                                  # 20 us * 40 MHz
    assert np.abs(y[0, i]) == pytest.approx(3.0 * N)


def test_range_of_peak_index():
    ax = range_axis(cfg.samples_per_pri, cfg.fs)
    assert ax[800] == pytest.approx(3000.0)
    assert ax[1] == pytest.approx(M_PER_SAMPLE)


def test_peak_phase_equals_reflection_phase():
    y = pulse_compress(echoes([Target(3000.0, 0.0, 1.0, phase_rad=0.9)]), PULSE)
    assert np.angle(y[0, 800]) == pytest.approx(0.9, abs=1e-6)


def test_compressed_shape_matches_analytic_autocorrelation():
    """|y| / N equals (T-|tau|)|sinc(k tau (T-|tau|))| / T (derived in README M1.8)."""
    y = np.abs(pulse_compress(echoes([Target(3000.0)]), PULSE)[0])
    lags = np.arange(-40, 41)
    tau = lags / cfg.fs
    T, k = cfg.pulse_width, cfg.chirp_rate
    theory = (T - np.abs(tau)) * np.abs(np.sinc(k * tau * (T - np.abs(tau)))) / T
    np.testing.assert_allclose(y[800 + lags] / N, theory, atol=3e-3)


def test_mainlobe_width_is_close_to_0p886_over_B():
    y = np.abs(interpolate_fft(pulse_compress(echoes([Target(3000.0)]), PULSE)[0], 16))
    y /= y.max()
    above = np.where(y > 1 / np.sqrt(2))[0]
    width_m = (above[-1] - above[0]) / 16 * M_PER_SAMPLE
    expected = 0.886 / cfg.bandwidth * SPEED_OF_LIGHT / 2          # 6.645 m
    assert width_m == pytest.approx(expected, rel=0.03)


def test_first_null_at_one_over_B_and_peak_sidelobe_minus_13_dB():
    y = np.abs(pulse_compress(echoes([Target(3000.0)]), PULSE)[0]) / N
    assert y[800 + 2] < 0.02                         # null at 1/B = 2 samples = 7.5 m
    assert 20 * np.log10(y[800 + 3]) == pytest.approx(-13.5, abs=0.2)


def test_compression_ratio_is_time_bandwidth_product():
    # uncompressed echo lasts T (400 samples); compressed null-to-null width is 2/B (4 samples)
    assert N / (1.0 * cfg.fs / cfg.bandwidth) == pytest.approx(cfg.time_bandwidth_product)


def test_echo_straddling_two_rows_is_not_truncated():
    # R = 29,940 m gives integer start sample 7984, so the echo crosses the row boundary at 8000
    y = pulse_compress(echoes([Target(29_940.0)], n_pulses=2), PULSE)
    assert np.unravel_index(np.argmax(np.abs(y)), y.shape) == (0, 7984)
    assert np.abs(y[0, 7984]) == pytest.approx(N)


def test_matched_filter_rejects_matrix_input():
    with pytest.raises(ValueError):
        matched_filter(np.zeros((2, 10), dtype=complex), PULSE)


# --------------------------------------------------------------- SNR and noise
def test_snr_gain_equals_N():
    assert output_snr_gain(PULSE) == pytest.approx(N)
    assert 10 * np.log10(output_snr_gain(PULSE)) == pytest.approx(26.02, abs=0.01)


def test_measured_snr_gain_on_simulated_data():
    tg = Target(3000.0, 0.0, amplitude=1.0)
    snr_in_db = -5.0
    sigma2 = 10 ** (-snr_in_db / 10)
    obs = simulate_observation(cfg, [tg], sigma2, rng=11)
    peak_power = np.abs(pulse_compress(obs.clean, PULSE)[0, 800]) ** 2
    noise_out = pulse_compress(obs.noisy - obs.clean, PULSE)
    snr_out_db = 10 * np.log10(peak_power / np.mean(np.abs(noise_out) ** 2))
    assert snr_out_db - snr_in_db == pytest.approx(26.02, abs=0.1)


def test_matched_filter_is_optimal_among_random_filters():
    """Cauchy-Schwarz: no other filter beats N * SNR_in."""
    rng = np.random.default_rng(0)
    for _ in range(50):
        h = rng.normal(size=N) + 1j * rng.normal(size=N)
        gain = np.abs(np.sum(h * PULSE)) ** 2 / np.sum(np.abs(h) ** 2)
        assert gain <= N + 1e-9
    h = np.conj(PULSE)
    assert np.abs(np.sum(h * PULSE)) ** 2 / np.sum(np.abs(h) ** 2) == pytest.approx(N)


@pytest.fixture(scope="module")
def noise_out():
    n = complex_awgn((64, 8000), 2.0, rng=3)
    return pulse_compress(n, PULSE).ravel()


def test_output_noise_power_is_N_sigma2(noise_out):
    assert np.mean(np.abs(noise_out) ** 2) == pytest.approx(N * 2.0, rel=0.01)
    assert output_noise_gain(PULSE) == pytest.approx(N)


def test_output_noise_power_is_exponential(noise_out):
    p = np.abs(noise_out) ** 2 / (N * 2.0)
    for pfa in (0.1, 0.01):
        assert np.mean(p > np.log(1 / pfa)) == pytest.approx(pfa, rel=0.1)


def test_output_noise_correlation_follows_sinc(noise_out):
    def corr(lag):
        return np.real(np.mean(noise_out[lag:] * np.conj(noise_out[:-lag]))) / np.mean(np.abs(noise_out) ** 2)
    assert corr(1) == pytest.approx(2 / np.pi, abs=0.01)          # sinc(0.5)
    assert corr(2) == pytest.approx(0.0, abs=0.01)                # sinc(1)
    assert corr(3) == pytest.approx(-2 / (3 * np.pi), abs=0.01)   # sinc(1.5)


def test_power_threshold_gives_requested_pfa():
    assert power_threshold(4.0, 1e-3) == pytest.approx(4.0 * np.log(1000))
    with pytest.raises(ValueError):
        power_threshold(1.0, 1.5)


# --------------------------------------------------------------- Doppler tolerance
def test_doppler_costs_almost_nothing_for_lfm():
    tg = Target(3000.0, 25.0, amplitude=1.0)             # f_D = 1667 Hz
    y = pulse_compress(echoes([tg], n_pulses=2), PULSE)
    f_d = tg.doppler_hz(cfg.wavelength)
    assert np.abs(y[0]).max() / N == pytest.approx(np.sinc(f_d * cfg.pulse_width), abs=1e-4)
    assert np.abs(y[0]).max() / N > 0.999


def test_range_doppler_coupling_shifts_the_peak_by_minus_fd_over_k():
    tg = Target(3000.0, 25.0, amplitude=1.0)
    y = pulse_compress(echoes([tg], n_pulses=2), PULSE)[0]
    i = int(np.argmax(np.abs(y)))
    shift_samples = refine_peak_fft(y, i) - 800
    expected = -tg.doppler_hz(cfg.wavelength) / cfg.chirp_rate * cfg.fs      # -0.0333 samples
    assert shift_samples == pytest.approx(expected, abs=0.01)


# --------------------------------------------------------------- peak refinement
@pytest.mark.parametrize("range_m", [3000.0, 3000.7, 3001.3, 3002.9])
def test_fft_refinement_recovers_fractional_range(range_m):
    y = pulse_compress(echoes([Target(range_m)]), PULSE)[0]
    i = int(np.argmax(np.abs(y)))
    r_est = refine_peak_fft(y, i) * M_PER_SAMPLE
    r_par = refine_peak_parabolic(np.abs(y), i) * M_PER_SAMPLE
    assert abs(r_est - range_m) < 0.05                # about 1 % of a range sample
    assert abs(r_par - range_m) < 0.15                # parabola: a few cm to 10 cm
    assert abs(r_est - range_m) <= abs(r_par - range_m) + 1e-9


# --------------------------------------------------------------- resolution
def _peaks_and_dip(separation_m, phase):
    x = echoes([Target(3000.0, 0, 1.0, 0.0), Target(3000.0 + separation_m, 0, 1.0, phase)])
    y = np.abs(interpolate_fft(pulse_compress(x, PULSE)[0][:2000], 16))
    pk, _ = sp_signal.find_peaks(y, height=0.5 * y.max())
    if len(pk) < 2:
        return len(pk), None
    return len(pk), 20 * np.log10(y[pk[0]:pk[-1]].min() / min(y[pk[0]], y[pk[-1]]))


def test_targets_2_resolution_cells_apart_are_resolved_for_any_phase():
    for phase in (0.0, np.pi / 4, np.pi / 2, np.pi, 3 * np.pi / 2):
        n_peaks, dip = _peaks_and_dip(2 * cfg.range_resolution, phase)
        assert n_peaks == 2 and dip < -20.0


def test_targets_closer_than_a_cell_merge_when_in_phase():
    n_peaks, _ = _peaks_and_dip(0.5 * cfg.range_resolution, 0.0)
    assert n_peaks == 1


def test_targets_one_cell_apart_in_quadrature_are_just_resolved():
    n_peaks, dip = _peaks_and_dip(cfg.range_resolution, np.pi / 2)
    assert n_peaks == 2 and -3.0 < dip < 0.0          # a shallow dip: resolved but marginal


# --------------------------------------------------------------- windowing
def _mainlobe_and_psl(window):
    y = np.abs(interpolate_fft(pulse_compress(echoes([Target(3000.0)]), PULSE, window)[0], 16))
    y /= y.max()
    k = int(np.argmax(y))
    minima = sp_signal.argrelmin(y[k:k + 8 * 16])[0]
    psl = 20 * np.log10(y[k + minima[0]:k + 80 * 16].max())
    above = np.where(y > 1 / np.sqrt(2))[0]
    return (above[-1] - above[0]) / 16 * M_PER_SAMPLE, psl


def test_hamming_lowers_sidelobes_and_widens_mainlobe():
    w_rect, psl_rect = _mainlobe_and_psl(None)
    w_ham, psl_ham = _mainlobe_and_psl("hamming")
    assert psl_rect == pytest.approx(-13.3, abs=0.3)
    assert psl_ham < -40.0
    assert w_ham > 1.3 * w_rect


def test_window_snr_loss_matches_formula_and_simulation():
    w = np.hamming(N)                                  # symmetric, same as scipy get_window(..., fftbins=False)
    loss_formula = 10 * np.log10(np.sum(w) ** 2 / (N * np.sum(w ** 2)))
    assert mismatch_loss_db(PULSE, "hamming") == pytest.approx(loss_formula, abs=1e-9)
    assert mismatch_loss_db(PULSE, "hamming") == pytest.approx(-1.35, abs=0.01)
    # simulation: peak^2 / noise power at the output
    peak = np.abs(pulse_compress(echoes([Target(3000.0)]), PULSE, "hamming")[0, 800])
    assert peak == pytest.approx(peak_response(PULSE, "hamming"))
    noise = pulse_compress(complex_awgn((64, 8000), 1.0, 5), PULSE, "hamming")
    gain_sim = peak ** 2 / np.mean(np.abs(noise) ** 2)
    assert 10 * np.log10(gain_sim / N) == pytest.approx(-1.35, abs=0.05)


def test_window_array_length_is_checked():
    with pytest.raises(ValueError):
        matched_filter_taps(PULSE, window=np.ones(10))


# --------------------------------------------------------------- end to end
@pytest.fixture(scope="module")
def scenario_obs():
    sc = radar_equation_scenario(cfg)
    return sc, simulate_observation(cfg, sc.targets, sc.noise_power)


def test_three_targets_found_with_hamming_window(scenario_obs):
    sc, obs = scenario_obs
    n_out = output_noise_gain(PULSE, "hamming") * sc.noise_power
    est = estimate_ranges(pulse_compress(obs.noisy, PULSE, "hamming")[0], cfg.fs, n_out, 1e-6)
    assert len(est) == 3
    for e, t in zip(est, sc.targets):
        assert abs(e.range_m - t.range_m) < 1.5
        expected_db = 10 * np.log10(t.amplitude ** 2 * peak_response(PULSE, "hamming") ** 2 / n_out)
        assert e.peak_snr_db == pytest.approx(expected_db, abs=3.0)   # noise fluctuates the peak


def test_strong_target_sidelobes_cause_extra_peaks_without_a_window(scenario_obs):
    sc, obs = scenario_obs
    n_out = N * sc.noise_power
    est = estimate_ranges(pulse_compress(obs.noisy, PULSE)[0], cfg.fs, n_out, 1e-6)
    assert len(est) > 3        # sidelobes of the 43 dB target exceed the threshold


def test_noise_only_gives_no_detections():
    n = complex_awgn((64, 8000), 1.0, rng=1)
    assert estimate_ranges(pulse_compress(n, PULSE)[0], cfg.fs, N * 1.0, 1e-6) == []
