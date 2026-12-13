"""Propagation: delay, Doppler, attenuation, and the noise-free echo simulator.

Echo model (README, Milestone 2). For each target i and each transmitted pulse m,
transmitted at time t_m = m * PRI:

    R_im   = R_i - v_i * t_m                      range when pulse m leaves (stop-and-hop)
    tau_im = 2 * R_im / c                         round-trip delay
    x(t)  += alpha_i * s0(t - t_m - tau_im) * exp(j 2 pi f_D,i t),   f_D,i = 2 v_i / lambda

where s0(u) is the transmitted pulse (nonzero for 0 <= u < T) and t is time since
the first pulse. The result is reshaped to a (pulse, fast-time) matrix; an echo
that arrives after the next pulse was sent lands in a later row (range ambiguity).
"""

from __future__ import annotations

from typing import Callable, Iterable

import numpy as np

from radar.constants import SPEED_OF_LIGHT
from radar.target.target_model import Target


# ----------------------------------------------------------------------------
# Basic relations
# ----------------------------------------------------------------------------
def two_way_delay(range_m, c: float = SPEED_OF_LIGHT):
    """tau = 2 R / c  [s]"""
    return 2.0 * np.asarray(range_m) / c


def delay_to_range(tau, c: float = SPEED_OF_LIGHT):
    """R = c tau / 2  [m]"""
    return c * np.asarray(tau) / 2.0


def doppler_shift(velocity_mps, wavelength: float):
    """f_D = 2 v / lambda  [Hz]  (positive velocity = approaching)"""
    return 2.0 * np.asarray(velocity_mps) / wavelength


def doppler_to_velocity(doppler_hz, wavelength: float):
    """v = lambda f_D / 2  [m/s]"""
    return wavelength * np.asarray(doppler_hz) / 2.0


# ----------------------------------------------------------------------------
# Attenuation
# ----------------------------------------------------------------------------
def radar_equation_power(
    tx_power_w: float,
    antenna_gain: float,
    wavelength: float,
    rcs_m2: float,
    range_m,
):
    """Received echo power from the monostatic radar equation [W].

        P_r = P_t G^2 lambda^2 sigma / ((4 pi)^3 R^4)

    ``antenna_gain`` is linear (not dB). Same antenna for transmit and receive.
    """
    r = np.asarray(range_m, dtype=float)
    return (tx_power_w * antenna_gain**2 * wavelength**2 * rcs_m2) / ((4.0 * np.pi) ** 3 * r**4)


def two_way_amplitude_factor(range_m, ref_range_m: float):
    """Echo amplitude relative to a target at ``ref_range_m`` (equal RCS): (R_ref / R)^2."""
    return (ref_range_m / np.asarray(range_m, dtype=float)) ** 2


# ----------------------------------------------------------------------------
# Echo simulation
# ----------------------------------------------------------------------------
PulseFn = Callable[[np.ndarray], np.ndarray]


def _echo_window(t_start: float, pulse_width: float, fs: float, total: int):
    """Sample indices [i0, i1) covered by an echo starting at ``t_start``."""
    i0 = int(np.ceil(t_start * fs - 1e-9))
    i1 = int(np.ceil((t_start + pulse_width) * fs - 1e-9))
    return i0, min(i1, total)


def simulate_echoes(
    pulse_fn: PulseFn,
    pulse_width: float,
    targets: Iterable[Target],
    fs: float,
    pri: float,
    n_pulses: int,
    wavelength: float,
    c: float = SPEED_OF_LIGHT,
) -> np.ndarray:
    """Noise-free received data matrix of shape (n_pulses, samples_per_pri).

    ``pulse_fn(u)`` returns the transmitted pulse at times ``u`` (seconds since
    the pulse started); see ``radar.transmitter.lfm_pulse_at``.
    """
    n_pri = int(round(fs * pri))
    total = n_pulses * n_pri
    x = np.zeros(total, dtype=complex)

    for tg in targets:
        f_d = float(doppler_shift(tg.velocity_mps, wavelength))
        for m in range(n_pulses):
            t_tx = m * pri
            r_m = tg.range_at(t_tx)
            if r_m <= 0:
                raise ValueError(f"target reached range <= 0 at pulse {m}")
            t0 = t_tx + float(two_way_delay(r_m, c))
            i0, i1 = _echo_window(t0, pulse_width, fs, total)
            if i0 >= total or i1 <= i0:
                continue
            idx = np.arange(i0, i1)
            t_abs = idx / fs
            x[idx] += tg.alpha * pulse_fn(t_abs - t0) * np.exp(2j * np.pi * f_d * t_abs)
    return x.reshape(n_pulses, n_pri)


def demodulate_target_echo(
    x: np.ndarray,
    target: Target,
    pulse_fn: PulseFn,
    pulse_width: float,
    fs: float,
    pri: float,
    c: float = SPEED_OF_LIGHT,
) -> np.ndarray:
    """Coherently extract one complex value per pulse for a *known* target.

    For each pulse the received samples are correlated with the zero-Doppler
    delayed pulse (using the target's true delay). The result is
    ``alpha * exp(j 2 pi f_D m PRI)`` up to a constant, so its phase against the
    pulse index m is a straight line of slope 2 pi f_D PRI. Used to validate the
    Doppler model; the real receiver (M3, M4) does not know the delay.
    """
    n_pulses, n_pri = x.shape
    stream = x.ravel()
    z = np.zeros(n_pulses, dtype=complex)
    for m in range(n_pulses):
        t0 = m * pri + float(two_way_delay(target.range_at(m * pri), c))
        i0, i1 = _echo_window(t0, pulse_width, fs, stream.size)
        idx = np.arange(i0, i1)
        template = pulse_fn(idx / fs - t0)
        z[m] = np.sum(stream[idx] * np.conj(template))
    return z
