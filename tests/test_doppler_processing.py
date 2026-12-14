"""Milestone 4 tests: slow-time FFT, windows, range-Doppler map, ambiguity, estimation."""

import numpy as np
import pytest

from configs.radar_config import DEFAULT_CONFIG as cfg
from configs.scenarios import snr_scenario
from radar.channel import complex_awgn, simulate_echoes, simulate_observation
from radar.receiver import (
    doppler_axis_hz,
    doppler_mismatch_loss_db,
    doppler_noise_gain,
    doppler_peak_gain,
    doppler_snr_gain,
    estimate_targets,
    find_rd_peaks,
    output_noise_gain,
    peak_response,
    pulse_compress,
    range_doppler_map,
    rd_noise_power,
    rd_peak_power,
    refine_doppler,
    slow_time_weights,
    velocity_axis,
)
from radar.target import Target
from radar.transmitter import lfm_chirp, lfm_pulse_at

_, PULSE = lfm_chirp(cfg.bandwidth, cfg.pulse_width, cfg.fs)
NP = cfg.n_pulses
BIN_V = cfg.velocity_resolution


def clean(targets):
    pf = lambda u: lfm_pulse_at(u, cfg.bandwidth, cfg.pulse_width)
    return simulate_echoes(pf, cfg.pulse_width, targets, cfg.fs, cfg.pri, NP, cfg.wavelength)


def test_axes():
    f = doppler_axis_hz(NP, cfg.prf)
    assert f[NP // 2] == 0 and f[1] - f[0] == pytest.approx(cfg.prf / NP)
    assert f[0] == pytest.approx(-cfg.prf / 2)
    v = velocity_axis(NP, cfg.prf, cfg.wavelength)
    assert v[1] - v[0] == pytest.approx(BIN_V)


def test_window_gains_match_formulas():
    assert doppler_snr_gain(NP) == pytest.approx(NP)
    assert doppler_mismatch_loss_db(NP) == pytest.approx(0.0)
    w = slow_time_weights(NP, "hamming")
    assert doppler_snr_gain(NP, "hamming") == pytest.approx(w.sum() ** 2 / (w ** 2).sum())
    assert doppler_mismatch_loss_db(NP, "hamming") == pytest.approx(-1.39, abs=0.01)
    assert doppler_mismatch_loss_db(NP, "hann") == pytest.approx(-1.83, abs=0.01)
    assert doppler_mismatch_loss_db(NP, ("chebwin", 70)) == pytest.approx(-2.18, abs=0.01)
    assert doppler_peak_gain(NP) == NP and doppler_noise_gain(NP) == NP


def test_noiseless_peak_at_bin_centre():
    v = 8 * BIN_V                          # exactly Doppler bin 8 above centre
    rd, _ = range_doppler_map(clean([Target(3000.0, v, 1.0)]), PULSE)
    p, q = np.unravel_index(np.argmax(np.abs(rd)), rd.shape)
    assert p == NP // 2 + 8 and q == 800
    assert np.abs(rd[p, q]) == pytest.approx(PULSE.size * NP, rel=1e-3)
    assert np.abs(rd[p, q]) ** 2 == pytest.approx(rd_peak_power(1.0, PULSE, None, None, NP), rel=1e-3)


@pytest.mark.parametrize("delta,expected_db", [(0.25, -0.91), (0.5, -3.92)])
def test_scalloping_rect(delta, expected_db):
    v = (8 + delta) * BIN_V
    rd, _ = range_doppler_map(clean([Target(3000.0, v, 1.0)]), PULSE)
    peak = np.abs(rd).max()
    assert 20 * np.log10(peak / (PULSE.size * NP)) == pytest.approx(expected_db, abs=0.15)


def test_velocity_aliasing():
    """+50 m/s appears at -25 m/s; 75 m/s appears at 0."""
    for v_true, v_app in ((50.0, -25.0), (75.0, 0.0), (-50.0, 25.0)):
        z = pulse_compress(clean([Target(3000.0, v_true, 1.0)]), PULSE)[:, 800]
        f = refine_doppler(z, cfg.prf)
        assert cfg.wavelength * f / 2 == pytest.approx(v_app, abs=0.05)


def test_refine_doppler_accuracy_noiseless():
    for v in (-30.3, 0.4, 12.345, 33.3):
        z = pulse_compress(clean([Target(3000.0, v, 1.0)]), PULSE)[:, 800]
        f = refine_doppler(z, cfg.prf)
        assert cfg.wavelength * f / 2 == pytest.approx(v, abs=0.02)


def test_two_targets_in_one_range_cell_resolved_at_two_bins():
    """Rect window: two equal targets 2 bins apart show two peaks for any relative phase."""
    for ph in (0.0, np.pi / 2, np.pi, 3 * np.pi / 2):
        x = clean([Target(3000.0, 0.0, 1.0, 0.0), Target(3000.0, 2 * BIN_V, 1.0, ph)])
        rd, _ = range_doppler_map(x, PULSE)
        col = np.abs(rd[:, 800])
        peaks = [i for i in range(1, NP - 1) if col[i] > col[i - 1] and col[i] > col[i + 1] and col[i] > 0.3 * col.max()]
        assert len(peaks) == 2


def test_noise_power_in_map():
    rng = np.random.default_rng(3)
    noise = complex_awgn((NP, cfg.samples_per_pri), 1.0, rng)
    for rw, dw in ((None, None), ("hamming", "hamming")):
        rd, _ = range_doppler_map(noise, PULSE, rw, dw)
        pred = rd_noise_power(1.0, PULSE, rw, dw, NP)
        assert np.mean(np.abs(rd) ** 2) == pytest.approx(pred, rel=0.02)
        # exponential tail: P(|z|^2 > 3 sigma^2) = exp(-3)
        assert np.mean(np.abs(rd) ** 2 > 3 * pred) == pytest.approx(np.exp(-3), rel=0.05)


def test_noise_only_has_no_detections():
    rng = np.random.default_rng(11)
    noise = complex_awgn((NP, cfg.samples_per_pri), 1.0, rng)
    rd, _ = range_doppler_map(noise, PULSE, "hamming", "hamming")
    assert find_rd_peaks(rd, rd_noise_power(1.0, PULSE, "hamming", "hamming", NP), 1e-7) == []


def test_find_peaks_validates_pfa():
    with pytest.raises(ValueError):
        find_rd_peaks(np.zeros((4, 4)), 1.0, pfa=0.0)


def test_weak_targets_found_only_after_doppler_integration():
    sc = snr_scenario([-16.0, -20.0, -24.0])
    obs = simulate_observation(cfg, sc.targets, sc.noise_power)
    win = "hamming"
    n_mf = output_noise_gain(PULSE, win) * sc.noise_power
    # single matched filter: all three are below the 1e-7 threshold
    for t in sc.targets:
        mf_db = 10 * np.log10(t.amplitude ** 2 * peak_response(PULSE, win) ** 2 / n_mf)
        assert mf_db < 10 * np.log10(np.log(1e7))
    rd, comp = range_doppler_map(obs.noisy, PULSE, win, win)
    peaks = find_rd_peaks(rd, rd_noise_power(sc.noise_power, PULSE, win, win, NP), 1e-7)
    assert len(peaks) == 3
    est = estimate_targets(rd, comp, peaks, fs=cfg.fs, prf=cfg.prf, wavelength=cfg.wavelength,
                           chirp_rate=cfg.chirp_rate, doppler_window=win)
    for e, t in zip(est, sc.targets):
        assert e.range_m == pytest.approx(t.range_m, abs=0.6)
        assert e.velocity_mps == pytest.approx(t.velocity_mps, abs=0.3)


def test_estimates_noiseless_with_coupling_correction():
    tg = Target(4000.0, 20.0, 1.0)
    x = clean([tg])
    rd, comp = range_doppler_map(x, PULSE, "hamming", "hamming")
    peaks = find_rd_peaks(rd, 1e-12, 1e-7)
    assert len(peaks) >= 1
    top = max(peaks, key=lambda p: p.snr_db)
    kw = dict(fs=cfg.fs, prf=cfg.prf, wavelength=cfg.wavelength, chirp_rate=cfg.chirp_rate, doppler_window="hamming")
    with_c = estimate_targets(rd, comp, [top], correct_coupling=True, **kw)[0]
    without = estimate_targets(rd, comp, [top], correct_coupling=False, **kw)[0]
    # The estimate refers to the middle of the CPI: an approaching target (v > 0) has moved
    # v * (N_p - 1)/2 * PRI closer than its range at pulse 0.
    r_mid = 4000.0 - 20.0 * (NP - 1) / 2 * cfg.pri
    assert abs(with_c.range_m - r_mid) < abs(without.range_m - r_mid)
    assert with_c.range_m == pytest.approx(r_mid, abs=0.02)
    assert without.range_m - with_c.range_m == pytest.approx(-0.1, abs=0.005)   # f_D/k in metres
    assert with_c.velocity_mps == pytest.approx(20.0, abs=0.02)
