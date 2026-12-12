"""Validate the LFM waveform and pulse train against analytical expectations."""

import numpy as np
import pytest

from configs.radar_config import DEFAULT_CONFIG as cfg
from radar.transmitter import (
    instantaneous_frequency,
    lfm_chirp,
    occupied_bandwidth,
    power_spectrum_db,
    pulse_train,
)


@pytest.fixture(scope="module")
def chirp():
    return lfm_chirp(cfg.bandwidth, cfg.pulse_width, cfg.fs)


def test_number_of_samples(chirp):
    t, s = chirp
    assert s.size == t.size == cfg.samples_per_pulse == 400


def test_time_axis_is_centred(chirp):
    t, _ = chirp
    assert t[0] == pytest.approx(-cfg.pulse_width / 2)
    assert t[1] - t[0] == pytest.approx(1.0 / cfg.fs)


def test_constant_modulus(chirp):
    _, s = chirp
    np.testing.assert_allclose(np.abs(s), 1.0, atol=1e-12)


def test_amplitude_scaling():
    _, s = lfm_chirp(cfg.bandwidth, cfg.pulse_width, cfg.fs, amplitude=3.0)
    np.testing.assert_allclose(np.abs(s), 3.0, atol=1e-12)


def test_instantaneous_frequency_is_linear_with_slope_k(chirp):
    t, s = chirp
    f = instantaneous_frequency(s, cfg.fs)
    t_mid = 0.5 * (t[:-1] + t[1:])
    np.testing.assert_allclose(f, cfg.chirp_rate * t_mid, rtol=1e-9, atol=1e-3)


def test_frequency_sweeps_minus_to_plus_half_bandwidth(chirp):
    _, s = chirp
    f = instantaneous_frequency(s, cfg.fs)
    assert f[0] == pytest.approx(-cfg.bandwidth / 2, abs=0.01 * cfg.bandwidth)
    assert f[-1] == pytest.approx(cfg.bandwidth / 2, abs=0.01 * cfg.bandwidth)
    assert np.all(np.diff(f) > 0)


def test_down_chirp_has_opposite_slope():
    _, s = lfm_chirp(cfg.bandwidth, cfg.pulse_width, cfg.fs, up=False)
    f = instantaneous_frequency(s, cfg.fs)
    assert np.all(np.diff(f) < 0)


def test_occupied_bandwidth_is_close_to_B(chirp):
    _, s = chirp
    bw99 = occupied_bandwidth(s, cfg.fs, 0.99)
    assert cfg.bandwidth <= bw99 <= 1.1 * cfg.bandwidth
    bw90 = occupied_bandwidth(s, cfg.fs, 0.90)
    assert 0.85 * cfg.bandwidth <= bw90 <= cfg.bandwidth


def test_spectrum_is_flat_in_band_and_low_out_of_band(chirp):
    _, s = chirp
    freqs, p_db = power_spectrum_db(s, cfg.fs)
    inside = np.abs(freqs) <= 0.9 * cfg.bandwidth / 2
    outside = np.abs(freqs) >= 1.2 * cfg.bandwidth / 2
    assert p_db[inside].min() > -4.0        # only small Fresnel ripple
    assert p_db[outside].max() < -15.0


def test_autocorrelation_mainlobe_width_is_one_over_B(chirp):
    """The chirp's autocorrelation has its first null at lag 1/B = 2 samples."""
    _, s = chirp
    r = np.abs(np.correlate(s, s, mode="full"))
    r /= r.max()
    zero = s.size - 1
    lag_null = int(round(cfg.fs / cfg.bandwidth))
    assert r[zero] == pytest.approx(1.0)
    assert r[zero + lag_null] < 0.02
    assert r[zero + lag_null - 1] > 0.5     # still inside the mainlobe one sample earlier


def test_peak_sidelobe_is_about_minus_13_dB(chirp):
    _, s = chirp
    r = np.abs(np.correlate(s, s, mode="full"))
    r /= r.max()
    zero = s.size - 1
    lag_null = int(round(cfg.fs / cfg.bandwidth))
    psl_db = 20 * np.log10(r[zero + lag_null:].max())
    assert -14.5 < psl_db < -12.5           # sinc-like sidelobe, unweighted


def test_pulse_train_shape(chirp):
    _, s = chirp
    train = pulse_train(s, cfg.pri, cfg.n_pulses, cfg.fs)
    assert train.shape == (cfg.n_pulses, cfg.samples_per_pri) == (64, 8000)


def test_pulse_train_rows_are_identical_pulse_then_zeros(chirp):
    _, s = chirp
    train = pulse_train(s, cfg.pri, cfg.n_pulses, cfg.fs)
    for row in train:
        np.testing.assert_array_equal(row[: s.size], s)
        assert np.all(row[s.size:] == 0)


def test_pulse_train_pulse_starts_are_one_pri_apart(chirp):
    _, s = chirp
    train = pulse_train(s, cfg.pri, 5, cfg.fs)
    stream = train.ravel()
    starts = [i for i in range(stream.size) if stream[i] != 0 and (i == 0 or stream[i - 1] == 0)]
    assert starts == [m * cfg.samples_per_pri for m in range(5)]


def test_pulse_train_energy_scales_with_number_of_pulses(chirp):
    _, s = chirp
    e_one = np.sum(np.abs(s) ** 2)
    train = pulse_train(s, cfg.pri, cfg.n_pulses, cfg.fs)
    assert np.sum(np.abs(train) ** 2) == pytest.approx(cfg.n_pulses * e_one)


def test_invalid_inputs_raise():
    with pytest.raises(ValueError):
        lfm_chirp(-1.0, 10e-6, 40e6)
    with pytest.raises(ValueError):
        lfm_chirp(20e6, 10e-6, 10e6)            # fs < B
    with pytest.raises(ValueError):
        lfm_chirp(20e6, 10.01e-6, 40e6)         # non-integer sample count
    with pytest.raises(ValueError):
        pulse_train(np.ones(50, dtype=complex), 1e-6, 3, 40e6)   # 50-sample pulse, 40-sample PRI
