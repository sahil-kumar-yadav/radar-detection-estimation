"""Milestone 5 tests: Neyman-Pearson detection, Pd/Pfa theory, ROC and CFAR."""

import numpy as np
import pytest

from configs.radar_config import DEFAULT_CONFIG as cfg
from configs.scenarios import snr_scenario
from radar.channel import complex_awgn, simulate_observation
from radar.constants import SPEED_OF_LIGHT
from radar.detection import (
    CFARConfig,
    ca_cfar_alpha,
    ca_cfar_pd_swerling1,
    calibrate_alpha,
    cfar_detect,
    design_alpha,
    detections_to_peaks,
    effective_training_cells,
    energy_detector_pd,
    fixed_threshold_detect,
    matched_filter_detector_pd,
    os_cfar_alpha,
    os_cfar_pfa,
    pd_nonfluctuating,
    pd_swerling1,
    pfa_for_threshold,
    required_snr_db,
    roc_curve,
    threshold_for_pfa,
)
from radar.receiver import range_doppler_map
from radar.transmitter import lfm_chirp

_, PULSE = lfm_chirp(cfg.bandwidth, cfg.pulse_width, cfg.fs)
DR = SPEED_OF_LIGHT / (2 * cfg.fs)


# ---------------------------------------------------------------- hypothesis testing
def test_threshold_pfa_roundtrip():
    for s2 in (0.5, 1.0, 7.0):
        for pfa in (1e-2, 1e-6):
            assert pfa_for_threshold(threshold_for_pfa(pfa, s2), s2) == pytest.approx(pfa, rel=1e-12)
    assert threshold_for_pfa(1e-6, 2.0) == pytest.approx(2.0 * np.log(1e6))


def test_invalid_pfa_rejected():
    for bad in (0.0, 1.0, -0.1):
        with pytest.raises(ValueError):
            threshold_for_pfa(bad, 1.0)
        with pytest.raises(ValueError):
            pd_nonfluctuating(10.0, bad)


def test_pd_equals_pfa_without_signal_and_monotone():
    for pfa in (1e-2, 1e-6):
        assert float(pd_nonfluctuating(0.0, pfa)) == pytest.approx(pfa, rel=1e-6)
        assert float(pd_swerling1(0.0, pfa)) == pytest.approx(pfa, rel=1e-12)
    snr = 10 ** (np.linspace(-5, 25, 100) / 10)
    for f in (pd_nonfluctuating, pd_swerling1):
        pd = f(snr, 1e-6)
        assert np.all(np.diff(pd) >= 0) and pd[0] < 0.01 and pd[-1] > 0.9


def test_required_snr_known_values():
    # classic textbook values for Pd = 0.9, Pfa = 1e-6
    assert required_snr_db(0.9, 1e-6, "swerling0") == pytest.approx(13.2, abs=0.1)
    assert required_snr_db(0.9, 1e-6, "swerling1") == pytest.approx(21.1, abs=0.1)
    assert required_snr_db(0.9, 1e-6, "swerling1") > required_snr_db(0.9, 1e-6, "swerling0")
    with pytest.raises(ValueError):
        required_snr_db(0.9, 1e-6, "nope")


@pytest.mark.parametrize("fluct", [False, True])
def test_cell_monte_carlo_matches_theory(fluct):
    rng = np.random.default_rng(7)
    n, snr_db, pfa = 400_000, 12.0, 1e-3
    snr = 10 ** (snr_db / 10)
    a = complex_awgn(n, snr, rng) if fluct else np.sqrt(snr) * np.exp(2j * np.pi * rng.random(n))
    z = a + complex_awgn(n, 1.0, rng)
    meas = np.mean(np.abs(z) ** 2 > np.log(1 / pfa))
    th = float((pd_swerling1 if fluct else pd_nonfluctuating)(snr, pfa))
    assert meas == pytest.approx(th, abs=0.004)


def test_noise_only_false_alarm_matches_exponential_law():
    rng = np.random.default_rng(1)
    z = complex_awgn(2_000_000, 2.0, rng)
    thr = threshold_for_pfa(1e-3, 2.0)
    assert np.mean(np.abs(z) ** 2 > thr) == pytest.approx(1e-3, rel=0.1)


def test_roc_is_monotone():
    pfa, pd = roc_curve(10.0)
    assert np.all(np.diff(pfa) > 0) and np.all(np.diff(pd) >= 0)


def test_matched_filter_beats_energy_detector():
    n, pfa = 400, 1e-6
    s = 10 ** (np.linspace(-25, 5, 3001) / 10)
    s_db = 10 * np.log10(s)
    mf = np.interp(0.9, matched_filter_detector_pd(s, n, pfa), s_db)
    en = np.interp(0.9, energy_detector_pd(s, n, pfa), s_db)
    assert mf == pytest.approx(required_snr_db(0.9, pfa) - 10 * np.log10(n), abs=0.01)   # gain N
    assert en - mf > 6.0                                                                  # about 8 dB worse
    # energy detector with a single sample is the plain square-law detector
    assert float(energy_detector_pd(10.0, 1, 1e-4)) == pytest.approx(float(pd_nonfluctuating(10.0, 1e-4)), rel=1e-9)


# ---------------------------------------------------------------- CFAR theory
def test_cfar_config_geometry():
    c = CFARConfig()
    assert c.footprint.shape == (7, 25) and c.n_train == 7 * 25 - 5 * 7 == 140
    assert not c.footprint[3, 12] and c.footprint[0, 0]
    with pytest.raises(ValueError):
        CFARConfig(guard_range=5, train_range=5)
    with pytest.raises(ValueError):
        CFARConfig(guard_doppler=-1)


def test_ca_alpha_formula_and_limit():
    assert ca_cfar_alpha(100, 1e-6) == pytest.approx(100 * (1e-6 ** (-0.01) - 1))
    assert ca_cfar_alpha(100000, 1e-6) == pytest.approx(np.log(1e6), rel=1e-3)     # known noise as N -> inf
    assert ca_cfar_alpha(8, 1e-6) > ca_cfar_alpha(32, 1e-6) > ca_cfar_alpha(140, 1e-6)


def test_ca_pd_formula_consistency():
    pfa = 1e-6
    assert float(ca_cfar_pd_swerling1(0.0, 32, pfa)) == pytest.approx(pfa, rel=1e-6)       # no signal -> Pfa
    big = float(ca_cfar_pd_swerling1(10 ** 2.1, 100000, pfa))
    assert big == pytest.approx(float(pd_swerling1(10 ** 2.1, pfa)), rel=1e-2)             # N -> inf = fixed threshold


def test_os_alpha_solves_pfa_equation():
    for n, k in ((140, 105), (32, 24), (16, 12)):
        a = os_cfar_alpha(n, k, 1e-5)
        assert os_cfar_pfa(a, n, k) == pytest.approx(1e-5, rel=1e-6)
    assert os_cfar_alpha(32, 24, 1e-6) > os_cfar_alpha(32, 24, 1e-3)
    with pytest.raises(ValueError):
        os_cfar_alpha(10, 0, 1e-3)


# ---------------------------------------------------------------- CFAR on simulated data
def test_cfar_false_alarm_rate_on_independent_cells():
    rng = np.random.default_rng(5)
    power = rng.exponential(1.0, (128, 4096))
    c = CFARConfig()
    for kind in ("ca", "os"):
        det = cfar_detect(power, c, 1e-3, kind).detections
        assert det.mean() == pytest.approx(1e-3, rel=0.12)


def test_cfar_is_scale_invariant_and_fixed_threshold_is_not():
    rng = np.random.default_rng(6)
    power = rng.exponential(1.0, (64, 1024))
    c = CFARConfig()
    for kind in ("ca", "os"):
        a = cfar_detect(power, c, 1e-3, kind).detections
        b = cfar_detect(100.0 * power, c, 1e-3, kind).detections
        assert np.array_equal(a, b)
    f1 = fixed_threshold_detect(power, 1.0, 1e-3).sum()
    f2 = fixed_threshold_detect(100.0 * power, 1.0, 1e-3).sum()
    assert f2 > 50 * f1


def test_cfar_holds_pfa_when_noise_level_steps():
    rng = np.random.default_rng(8)
    power = rng.exponential(1.0, (64, 2000))
    power[:, 1000:] *= 10.0                                   # noise 10 dB higher on the right
    cells = power.size
    fixed = fixed_threshold_detect(power, 1.0, 1e-4).sum()
    ca = cfar_detect(power, CFARConfig(), 1e-4, "ca").detections
    right = ca[:, 1020:].mean()
    left = ca[:, :980].mean()
    assert fixed > 0.4 * cells / 2 * 0.1                      # thousands of false alarms on the right
    assert left == pytest.approx(1e-4, abs=1.5e-4) and right == pytest.approx(1e-4, abs=1.5e-4)


def test_cfar_alpha_calibration_recovers_theory_for_independent_cells():
    rng = np.random.default_rng(9)
    maps = [rng.exponential(1.0, (64, 2000)) for _ in range(8)]
    c = CFARConfig()
    a = calibrate_alpha(maps, c, 1e-3, "ca")
    assert a == pytest.approx(design_alpha(c, 1e-3, "ca"), rel=0.04)
    both = calibrate_alpha(maps, c, [1e-2, 1e-3], "os")
    assert both[0] < both[1]


@pytest.fixture(scope="module")
def noise_maps():
    rng = np.random.default_rng(10)
    return [range_doppler_map(complex_awgn((cfg.n_pulses, cfg.samples_per_pri), 1.0, rng), PULSE, "hamming", "hamming")[0]
            for _ in range(5)]


def test_effective_training_cells():
    c = CFARConfig()
    n_h = effective_training_cells(c, PULSE, "hamming", "hamming")
    n_r = effective_training_cells(c, PULSE, None, None)
    assert 10 < n_h < n_r < c.n_train


def test_correlated_noise_needs_n_eff(noise_maps):
    """With Hamming windows the map's cells are correlated: design alpha over-alarms, N_eff fixes it."""
    c, pfa = CFARConfig(), 1e-3
    cells = sum(m.size for m in noise_maps)
    n_eff = effective_training_cells(c, PULSE, "hamming", "hamming")
    naive = sum(cfar_detect(m, c, pfa, "ca").detections.sum() for m in noise_maps) / cells / pfa
    fixed = sum(cfar_detect(m, c, pfa, "ca", n_eff=n_eff).detections.sum() for m in noise_maps) / cells / pfa
    assert naive > 1.4
    assert fixed == pytest.approx(1.0, abs=0.25)


def test_calibrated_alpha_on_correlated_noise(noise_maps):
    c, pfa = CFARConfig(), 1e-3
    a = calibrate_alpha(noise_maps[:3], c, pfa, "os")
    test = noise_maps[3:]
    rate = sum(cfar_detect(m, c, pfa, "os", alpha=a).detections.sum() for m in test) / sum(m.size for m in test)
    assert rate == pytest.approx(pfa, rel=0.3)


def test_ca_masked_by_interferer_but_os_is_not():
    sc = snr_scenario([-2.0, -17.0], geometry=[(3000.0, 9.375), (3030.0, 9.375)])
    rd, _ = range_doppler_map(simulate_observation(cfg, sc.targets, 1.0).noisy, PULSE, "hamming", "hamming")
    rd = rd[:, :3200]
    c = CFARConfig()
    n_eff = effective_training_cells(c, PULSE, "hamming", "hamming")
    ca = cfar_detect(rd, c, 1e-5, "ca", n_eff=n_eff).detections
    os_ = cfar_detect(rd, c, 1e-5, "os", alpha=1.1 * design_alpha(c, 1e-5, "os")).detections
    row, q = cfg.n_pulses // 2 + 8, int(round(3030 / DR))
    near = (slice(row - 1, row + 2), slice(q - 1, q + 2))
    assert ca[(slice(row - 1, row + 2), slice(q - 12, q - 4))].any()     # strong target found by CA
    assert not ca[near].any()                                            # weak target masked
    assert os_[near].any()                                               # OS still sees it


def test_end_to_end_weak_targets_with_ca_cfar():
    sc = snr_scenario([-14.0, -17.0, -16.0])
    rd, _ = range_doppler_map(simulate_observation(cfg, sc.targets, 1.0).noisy, PULSE, "hamming", "hamming")
    rd = rd[:, :3200]
    c = CFARConfig()
    n_eff = effective_training_cells(c, PULSE, "hamming", "hamming")
    peaks = detections_to_peaks(rd, cfar_detect(rd, c, 1e-5, "ca", n_eff=n_eff).detections)
    found = 0
    for t in sc.targets:
        p0 = cfg.n_pulses // 2 + t.velocity_mps / cfg.velocity_resolution
        found += any(abs(pk.range_index - t.range_m / DR) <= 3 and abs(pk.doppler_index - p0) <= 2 for pk in peaks)
    assert found == 3 and len(peaks) <= 5


def test_detections_to_peaks_keeps_local_maxima_only():
    rd = np.zeros((8, 10), dtype=complex)
    rd[3, 4], rd[3, 5], rd[6, 8] = 5.0, 3.0, 4.0
    det = np.abs(rd) > 1.0
    peaks = detections_to_peaks(rd, det)
    assert [(p.doppler_index, p.range_index) for p in peaks] == [(3, 4), (6, 8)]
