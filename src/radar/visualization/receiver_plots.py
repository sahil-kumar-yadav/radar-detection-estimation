"""Plots for the receiver (Milestone 3)."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from scipy import signal as sp_signal

from radar.channel import complex_awgn, simulate_echoes
from radar.constants import SPEED_OF_LIGHT
from radar.receiver import (
    estimate_ranges,
    interpolate_fft,
    mismatch_loss_db,
    output_noise_gain,
    peak_response,
    power_threshold,
    pulse_compress,
    range_axis,
)
from radar.target import Target
from radar.transmitter import lfm_pulse_at


def _db(p):
    return 10 * np.log10(p + 1e-12)


def _label(window):
    return "rectangular (matched)" if window is None else f"{window} window"


def plot_pulse_compression(obs, cfg, pulse, windows=(None, "hamming"), pfa=1e-6, max_range_m=10_000.0):
    """Raw echo, then the compressed output for each window, with threshold and detections."""
    n_keep = int(2 * max_range_m / SPEED_OF_LIGHT * cfg.fs)
    ax_r = range_axis(n_keep, cfg.fs) / 1e3
    fig, axes = plt.subplots(1 + len(windows), 1, figsize=(10, 3.2 * (1 + len(windows))), sharex=True)
    axes[0].plot(ax_r, _db(np.abs(obs.noisy[0, :n_keep]) ** 2 / obs.noise_power), color="tab:gray", lw=0.7)
    axes[0].set_ylim(-20, 60)
    axes[0].set_ylabel("|x|$^2$ / noise (dB)")
    axes[0].set_title("Before compression: echoes are 1.5 km wide blocks, the 8 km echo is hidden")
    for ax, win in zip(axes[1:], windows):
        y = pulse_compress(obs.noisy, pulse, win)[0]
        n_out = output_noise_gain(pulse, win) * obs.noise_power
        ax.plot(ax_r, _db(np.abs(y[:n_keep]) ** 2 / n_out), color="tab:blue", lw=0.8)
        ax.axhline(_db(power_threshold(n_out, pfa) / n_out), color="tab:red", ls="--", lw=1,
                   label=f"threshold, per-cell $P_{{fa}}$ = {pfa:g}")
        est = estimate_ranges(y, cfg.fs, n_out, pfa)
        ax.plot([e.range_m / 1e3 for e in est], [e.peak_snr_db for e in est], "v", color="tab:red", ms=5,
                label=f"{len(est)} peaks above threshold")
        ax.set_ylim(-20, 60)
        ax.set_ylabel("|y|$^2$ / noise (dB)")
        ax.set_title(f"After pulse compression, {_label(win)}")
        ax.legend(loc="upper right", fontsize=8)
    for ax in axes:
        ax.grid(alpha=0.3)
        for tg in obs.targets:
            ax.axvline(tg.range_m / 1e3, color="tab:green", ls=":", lw=0.8)
    axes[-1].set_xlabel("Range (km)")
    fig.tight_layout()
    return fig


def plot_mainlobe(cfg, pulse, half_span_m: float = 60.0):
    """Compressed single target against the analytic sinc, with width and nulls marked."""
    pf = lambda u: lfm_pulse_at(u, cfg.bandwidth, cfg.pulse_width)
    x = simulate_echoes(pf, cfg.pulse_width, [Target(3000.0)], cfg.fs, cfg.pri, 1, cfg.wavelength)
    y = pulse_compress(x, pulse)[0]
    up = 32
    yu = np.abs(interpolate_fft(y, up))
    centre = 800 * up
    span = int(half_span_m / (SPEED_OF_LIGHT / (2 * cfg.fs)) * up)
    sl = slice(centre - span, centre + span + 1)
    r_m = (np.arange(yu.size)[sl] - centre) / up * SPEED_OF_LIGHT / (2 * cfg.fs)
    m = yu[sl] / yu[sl].max()
    tau = 2 * r_m / SPEED_OF_LIGHT
    T, k = cfg.pulse_width, cfg.chirp_rate
    theory = (T - np.abs(tau)) * np.abs(np.sinc(k * tau * (T - np.abs(tau)))) / T
    fig, ax = plt.subplots(figsize=(9, 4.8))
    ax.plot(r_m, _db(m ** 2), color="tab:blue", lw=2, label="simulated, after matched filter")
    ax.plot(r_m, _db(theory ** 2), "--", color="tab:red", lw=1.2, label=r"theory $(T-|\tau|)\,|\mathrm{sinc}(k\tau(T-|\tau|))|$")
    ax.axhline(-3, color="k", lw=0.6, ls=":")
    for edge in (-cfg.range_resolution, cfg.range_resolution):
        ax.axvline(edge, color="tab:green", ls=":", lw=1)
    ax.set_ylim(-50, 3)
    ax.set_xlabel("Range offset from the true target (m); green: $\\pm c/(2B)$ = $\\pm$7.5 m")
    ax.set_ylabel("Compressed power (dB, normalised)")
    ax.set_title("Pulse compression: a 1.5 km echo becomes a peak a few metres wide")
    ax.grid(alpha=0.3)
    ax.legend()
    fig.tight_layout()
    return fig


def plot_resolution(cfg, pulse, separations=(3.75, 7.5, 11.25, 15.0), phases=(0.0, np.pi / 2, np.pi)):
    """Two equal targets: whether they separate depends on separation and relative phase."""
    pf = lambda u: lfm_pulse_at(u, cfg.bandwidth, cfg.pulse_width)
    up = 16
    fig, axes = plt.subplots(2, 2, figsize=(11, 7), sharey=True)
    colors = ("tab:blue", "tab:orange", "tab:green")
    for ax, d in zip(axes.ravel(), separations):
        for ph, col in zip(phases, colors):
            x = simulate_echoes(pf, cfg.pulse_width, [Target(3000.0, 0, 1.0, 0.0), Target(3000.0 + d, 0, 1.0, ph)],
                                cfg.fs, cfg.pri, 1, cfg.wavelength)
            y = np.abs(interpolate_fft(pulse_compress(x, pulse)[0][:2000], up))
            r = (np.arange(y.size) / up - 800) * SPEED_OF_LIGHT / (2 * cfg.fs)
            sel = (r > -20) & (r < d + 20)
            ax.plot(r[sel], y[sel] / 400, color=col, lw=1.6, label=f"relative phase {ph / np.pi:g} $\\pi$")
        ax.axvline(0, color="k", ls=":", lw=0.8)
        ax.axvline(d, color="k", ls=":", lw=0.8)
        ax.set_title(f"separation {d:g} m  ({d / cfg.range_resolution:g} $\\Delta R$)")
        ax.grid(alpha=0.3)
        ax.set_xlabel("Range offset (m)")
    axes[0, 0].set_ylabel("|y| / N")
    axes[1, 0].set_ylabel("|y| / N")
    axes[0, 0].legend(fontsize=8)
    fig.suptitle("Two equal targets after compression (dotted lines: true positions)")
    fig.tight_layout()
    return fig


def plot_windows(cfg, pulse, windows=(None, "hamming", "hann"), half_span_m: float = 150.0):
    """Sidelobe level against mainlobe width for different filter windows."""
    pf = lambda u: lfm_pulse_at(u, cfg.bandwidth, cfg.pulse_width)
    x = simulate_echoes(pf, cfg.pulse_width, [Target(3000.0)], cfg.fs, cfg.pri, 1, cfg.wavelength)
    up = 16
    fig, ax = plt.subplots(figsize=(9.5, 5))
    for win in windows:
        y = np.abs(interpolate_fft(pulse_compress(x, pulse, win)[0], up))
        y /= y.max()
        r = (np.arange(y.size) / up - 800) * SPEED_OF_LIGHT / (2 * cfg.fs)
        sel = np.abs(r) < half_span_m
        k = int(np.argmax(y))
        minima = sp_signal.argrelmin(y[k : k + 8 * up])[0]
        psl = 20 * np.log10(y[k + minima[0] : k + 80 * up].max())
        ax.plot(r[sel], 20 * np.log10(y[sel] + 1e-9), lw=1.3,
                label=f"{_label(win)}: PSL {psl:.1f} dB, SNR loss {mismatch_loss_db(pulse, win):.2f} dB")
    ax.set_ylim(-80, 3)
    ax.set_xlabel("Range offset (m)")
    ax.set_ylabel("Compressed amplitude (dB, normalised)")
    ax.set_title("Windowing trades SNR and mainlobe width for lower sidelobes")
    ax.grid(alpha=0.3)
    ax.legend(fontsize=8)
    fig.tight_layout()
    return fig


def plot_noise_after_mf(cfg, pulse, noise_power: float = 1.0, seed: int = 0):
    """Noise at the matched-filter output: exponential power law and sinc correlation."""
    n = complex_awgn((64, 8000), noise_power, seed)
    y = pulse_compress(n, pulse).ravel()
    n_out = output_noise_gain(pulse) * noise_power
    p = np.abs(y) ** 2 / n_out
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))
    axes[0].hist(p, bins=80, range=(0, 6), density=True, color="tab:blue", alpha=0.6, label="simulated")
    xs = np.linspace(0, 6, 200)
    axes[0].plot(xs, np.exp(-xs), "r-", lw=2, label=r"theory $e^{-x}$")
    axes[0].set_xlabel(r"$|y|^2 / (N\sigma^2)$")
    axes[0].set_ylabel("Probability density")
    axes[0].set_title("Output noise power is still exponential")
    axes[0].legend()
    axes[0].grid(alpha=0.3)
    lags = np.arange(0, 9)
    corr = [np.real(np.mean(y[l:] * np.conj(y[: y.size - l]))) / np.mean(np.abs(y) ** 2) for l in lags]
    axes[1].stem(lags, corr, basefmt=" ", label="simulated")
    fine = np.linspace(0, 8, 400)
    axes[1].plot(fine, np.sinc(fine * cfg.bandwidth / cfg.fs), "r-", lw=1.5,
                 label=r"theory $\mathrm{sinc}(B\,\tau)$")
    axes[1].set_xlabel("Lag (samples, 25 ns each)")
    axes[1].set_ylabel("Normalised correlation of output noise")
    axes[1].set_title("Neighbouring range cells are correlated")
    axes[1].legend()
    axes[1].grid(alpha=0.3)
    fig.tight_layout()
    return fig
