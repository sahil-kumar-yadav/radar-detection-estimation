"""Plots for the channel simulation (Milestone 2)."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np

from radar.channel.noise import complex_awgn, snr_db
from radar.channel.propagation import delay_to_range, radar_equation_power
from radar.constants import SPEED_OF_LIGHT


def _range_axis(fs: float, n: int) -> np.ndarray:
    """Range [m] of fast-time sample n: R = c n / (2 fs)."""
    return delay_to_range(np.arange(n) / fs)


def plot_received_pulse(obs, cfg, pulse_index: int = 0, max_range_m: float = 10_000.0):
    """One received PRI: noise-free echoes against the noisy measurement."""
    n_keep = int(2 * max_range_m / SPEED_OF_LIGHT * cfg.fs)
    rng_axis = _range_axis(cfg.fs, n_keep)
    clean = np.abs(obs.clean[pulse_index, :n_keep]) ** 2 / obs.noise_power
    noisy = np.abs(obs.noisy[pulse_index, :n_keep]) ** 2 / obs.noise_power
    to_db = lambda p: 10 * np.log10(p + 1e-12)
    fig, axes = plt.subplots(2, 1, figsize=(10, 6.5), sharex=True)
    axes[0].plot(rng_axis / 1e3, to_db(clean), color="tab:green", lw=1.2)
    axes[0].set_ylim(-20, 30)
    axes[0].set_ylabel("Echo power / noise power (dB)")
    axes[0].set_title("Noise-free echoes (pulse 0): three targets, attenuation falls with range")
    axes[1].plot(rng_axis / 1e3, to_db(noisy), color="tab:gray", lw=0.7)
    axes[1].set_ylim(-20, 30)
    axes[1].set_ylabel("|x|$^2$ / noise power (dB)")
    axes[1].set_xlabel("Range = c n / (2 f$_s$)  (km)")
    axes[1].set_title("Same pulse with complex AWGN: the weaker echoes are hidden")
    for ax in axes:
        ax.grid(alpha=0.3)
        for tg in obs.targets:
            ax.axvline(tg.range_m / 1e3, color="tab:red", ls="--", lw=0.8)
    fig.tight_layout()
    return fig


def plot_data_matrix(obs, cfg, max_range_m: float = 10_000.0):
    """Slow-time by fast-time magnitude, noise-free and noisy."""
    n_keep = int(2 * max_range_m / SPEED_OF_LIGHT * cfg.fs)
    ext = [0, max_range_m / 1e3, cfg.n_pulses, 0]
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.6), sharey=True)
    for ax, data, title in ((axes[0], obs.clean, "Noise-free"), (axes[1], obs.noisy, "With noise")):
        p = 10 * np.log10(np.abs(data[:, :n_keep]) ** 2 / obs.noise_power + 1e-12)
        im = ax.imshow(p, aspect="auto", extent=ext, vmin=-10, vmax=25, cmap="viridis",
                       interpolation="nearest")
        ax.set_xlabel("Range (km)")
        ax.set_title(title)
    axes[0].set_ylabel("Pulse index m (slow time)")
    fig.colorbar(im, ax=axes, label="|x|$^2$ / noise power (dB)")
    return fig


def plot_slow_time_phase(z: np.ndarray, pri: float, doppler_hz: float):
    """Unwrapped phase of the per-pulse target echo against the Doppler prediction."""
    m = np.arange(z.size)
    phase = np.unwrap(np.angle(z))
    pred = phase[0] + 2 * np.pi * doppler_hz * pri * m
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.plot(m, phase, "o", ms=4, color="tab:blue", label="simulated echo")
    ax.plot(m, pred, "-", color="tab:red", label=rf"theory: slope $2\pi f_D\,PRI$,  $f_D$ = {doppler_hz:.0f} Hz")
    ax.set_xlabel("Pulse index m")
    ax.set_ylabel("Unwrapped phase (rad)")
    ax.set_title("Doppler appears as a linear phase change from pulse to pulse")
    ax.grid(alpha=0.3)
    ax.legend()
    fig.tight_layout()
    return fig


def plot_noise_statistics(noise_power: float = 1.0, n: int = 200_000, seed: int = 0):
    """IQ scatter and the exponential law of the noise power."""
    noise = complex_awgn(n, noise_power, seed)
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))
    axes[0].plot(noise.real[:3000], noise.imag[:3000], ".", ms=2, alpha=0.5, color="tab:blue")
    axes[0].set_aspect("equal")
    axes[0].set_xlabel("I")
    axes[0].set_ylabel("Q")
    axes[0].set_title("Complex AWGN: circular IQ cloud")
    axes[0].grid(alpha=0.3)
    p = np.abs(noise) ** 2 / noise_power
    axes[1].hist(p, bins=80, range=(0, 6), density=True, color="tab:blue", alpha=0.6, label="simulated")
    x = np.linspace(0, 6, 200)
    axes[1].plot(x, np.exp(-x), "r-", lw=2, label=r"theory $e^{-x}$")
    axes[1].set_xlabel(r"$|n|^2/\sigma^2$")
    axes[1].set_ylabel("Probability density")
    axes[1].set_title("Noise power is exponentially distributed")
    axes[1].legend()
    axes[1].grid(alpha=0.3)
    fig.tight_layout()
    return fig


def plot_loss_vs_range(cfg, noise_power: float, tx_power_w: float, antenna_gain: float,
                       rcs_m2: float, marks=()):
    """Per-sample SNR from the radar equation against range (R^-4 law)."""
    r = np.linspace(500, 30_000, 400)
    p = radar_equation_power(tx_power_w, antenna_gain, cfg.wavelength, rcs_m2, r)
    s = snr_db(p, noise_power)
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.semilogx(r / 1e3, s, color="tab:purple", lw=2)
    ax.axhline(0, color="k", lw=0.8)
    for rr, label in marks:
        sv = snr_db(radar_equation_power(tx_power_w, antenna_gain, cfg.wavelength, rcs_m2, rr), noise_power)
        ax.plot(rr / 1e3, sv, "o", color="tab:red")
        ax.annotate(f"{label}\n{sv:.1f} dB", (rr / 1e3, sv), textcoords="offset points",
                    xytext=(8, 6), fontsize=9)
    ax.set_xlabel("Range (km)")
    ax.set_ylabel("Per-sample input SNR (dB)")
    ax.set_title(r"Two-way loss: power falls as $R^{-4}$ (12 dB per doubling of range)")
    ax.grid(alpha=0.3, which="both")
    fig.tight_layout()
    return fig
