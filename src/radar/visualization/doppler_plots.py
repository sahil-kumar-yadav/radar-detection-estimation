"""Plots for Doppler processing and the range-Doppler map (Milestone 4)."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np

from radar.channel import simulate_echoes
from radar.constants import SPEED_OF_LIGHT
from radar.receiver import (
    doppler_mismatch_loss_db,
    doppler_snr_gain,
    pulse_compress,
    refine_doppler,
    slow_time_weights,
    velocity_axis,
)
from radar.target import Target
from radar.transmitter import lfm_pulse_at


def _db(p):
    return 10 * np.log10(p + 1e-12)


def _slow_time(cfg, pulse, targets, range_cell: int):
    """Noise-free compressed slow-time vector at one range cell."""
    pf = lambda u: lfm_pulse_at(u, cfg.bandwidth, cfg.pulse_width)
    x = simulate_echoes(pf, cfg.pulse_width, targets, cfg.fs, cfg.pri, cfg.n_pulses, cfg.wavelength)
    return pulse_compress(x, pulse)[:, range_cell]


def plot_range_doppler_map(rd, noise_power_rd, cfg, peaks=(), targets=(), max_range_m=10_000.0, title=None, ax=None,
                           vmax=None):
    """Range-Doppler map in dB above the noise, with detections and true targets marked."""
    n_keep = int(2 * max_range_m / SPEED_OF_LIGHT * cfg.fs)
    vel = velocity_axis(rd.shape[0], cfg.prf, cfg.wavelength)
    p_db = _db(np.abs(rd[:, :n_keep]) ** 2 / noise_power_rd)
    own = ax is None
    if own:
        fig, ax = plt.subplots(figsize=(10, 5))
    else:
        fig = ax.figure
    dv = vel[1] - vel[0]
    ext = [0, max_range_m / 1e3, vel[0] - dv / 2, vel[-1] + dv / 2]
    im = ax.imshow(p_db, aspect="auto", origin="lower", extent=ext, vmin=-5, vmax=vmax or max(40, p_db.max()),
                   cmap="viridis", interpolation="nearest")
    for t in targets:
        ax.plot(t.range_m / 1e3, t.velocity_mps, "o", mfc="none", mec="white", ms=14, mew=1.5)
    if peaks:
        ax.plot([pk.range_index * SPEED_OF_LIGHT / (2 * cfg.fs) / 1e3 for pk in peaks],
                [vel[pk.doppler_index] for pk in peaks], "x", color="tab:red", ms=7, mew=2)
    ax.set_xlim(ext[0], ext[1])
    ax.set_ylim(ext[2], ext[3])
    ax.set_xlabel("Range (km)")
    ax.set_ylabel("Radial velocity (m/s)")
    ax.set_title(title or "Range-Doppler map")
    fig.colorbar(im, ax=ax, label="dB above noise")
    if own:
        fig.tight_layout()
    return fig


def plot_window_comparison(maps, cfg, targets):
    """Several range-Doppler maps side by side: ``maps`` is a list of (title, rd, noise, peaks)."""
    fig, axes = plt.subplots(1, len(maps), figsize=(5.2 * len(maps), 4.8), sharey=True)
    for ax, (title, rd, noise, peaks) in zip(np.atleast_1d(axes), maps):
        plot_range_doppler_map(rd, noise, cfg, peaks, targets, title=f"{title}\n{len(peaks)} peaks above threshold",
                               ax=ax, vmax=60)
    fig.tight_layout()
    return fig


def plot_gain_cascade(per_sample_snr_db, after_mf_db, after_fft_db, threshold_db):
    """Peak SNR of each target at the three stages of the receiver."""
    n = len(per_sample_snr_db)
    x = np.arange(n)
    wdt = 0.26
    fig, ax = plt.subplots(figsize=(9, 4.8))
    ax.bar(x - wdt, per_sample_snr_db, wdt, label="per sample (input)", color="tab:gray")
    ax.bar(x, after_mf_db, wdt, label="after pulse compression", color="tab:blue")
    ax.bar(x + wdt, after_fft_db, wdt, label="after slow-time FFT", color="tab:green")
    ax.axhline(threshold_db, color="tab:red", ls="--", label=f"threshold ({threshold_db:.1f} dB)")
    ax.axhline(0, color="k", lw=0.8)
    ax.set_xticks(x)
    ax.set_xticklabels([f"target {i + 1}" for i in x])
    ax.set_ylabel("SNR (dB)")
    ax.set_title("Coherent processing gain: below the noise to well above the threshold")
    ax.legend(fontsize=8)
    ax.grid(alpha=0.3, axis="y")
    fig.tight_layout()
    return fig


def plot_doppler_windows(cfg, pulse, windows=(None, "hamming", "hann"), v_bin=8):
    """Doppler spectrum of a single target at a bin centre, for different slow-time windows."""
    f_d = v_bin * cfg.prf / cfg.n_pulses
    tg = Target(3000.0, cfg.wavelength * f_d / 2, 1.0)
    z = _slow_time(cfg, pulse, [tg], 800)
    nfft = 16 * cfg.n_pulses
    fig, ax = plt.subplots(figsize=(9.5, 5))
    for win in windows:
        w = slow_time_weights(cfg.n_pulses, win)
        spec = np.fft.fftshift(np.abs(np.fft.fft(z * w, nfft)))
        spec /= spec.max()
        f = (np.arange(nfft) - nfft // 2) * cfg.prf / nfft
        name = "rectangular" if win is None else win
        ax.plot(f * cfg.wavelength / 2 - 0, 20 * np.log10(spec + 1e-9), lw=1.4,
                label=f"{name}: loss {doppler_mismatch_loss_db(cfg.n_pulses, win):.2f} dB")
    ax.set_xlim(-37.5, 37.5)
    ax.set_ylim(-90, 3)
    ax.set_xlabel("Radial velocity (m/s); target at +9.375 m/s = exactly bin 8")
    ax.set_ylabel("Slow-time spectrum (dB, normalised)")
    ax.set_title("Doppler sidelobes against mainlobe width, 64 pulses")
    ax.grid(alpha=0.3)
    ax.legend(fontsize=8)
    fig.tight_layout()
    return fig


def plot_scalloping(cfg, windows=(None, "hann", "hamming")):
    """Peak amplitude against the offset of the Doppler frequency from the nearest bin centre."""
    n = cfg.n_pulses
    offsets = np.linspace(0, 0.5, 51)
    fig, ax = plt.subplots(figsize=(8, 4.8))
    for win in windows:
        w = slow_time_weights(n, win)
        peaks = []
        for d in offsets:
            z = np.exp(2j * np.pi * (8 + d) / n * np.arange(n)) * w
            peaks.append(np.abs(np.fft.fft(z)).max())
        peaks = np.array(peaks) / peaks[0]
        name = "rectangular" if win is None else win
        ax.plot(offsets, 20 * np.log10(peaks), lw=2, label=f"{name}: {20 * np.log10(peaks[-1]):.2f} dB at half a bin")
    ax.plot(offsets, 20 * np.log10(np.abs(np.sinc(offsets))), "k--", lw=1, label=r"rectangular, $\mathrm{sinc}(\delta)$")
    ax.set_xlabel("Frequency offset from bin centre (bins)")
    ax.set_ylabel("Peak amplitude (dB)")
    ax.set_title("Scalloping loss: a target between two Doppler bins looks weaker")
    ax.grid(alpha=0.3)
    ax.legend(fontsize=8)
    fig.tight_layout()
    return fig


def plot_velocity_ambiguity(cfg, pulse):
    """Apparent against true velocity from simulated data: the sawtooth of velocity ambiguity."""
    v_true = np.arange(-100.0, 100.1, 6.25)
    v_app = []
    for v in v_true:
        z = _slow_time(cfg, pulse, [Target(3000.0, float(v), 1.0)], 800)
        f = refine_doppler(z, cfg.prf)
        v_app.append(cfg.wavelength * f / 2)
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.plot(v_true, v_true, ":", color="gray", label="true = apparent")
    ax.plot(v_true, v_app, "o", color="tab:blue", ms=4, label="simulated apparent velocity")
    vmax = cfg.max_unambiguous_velocity
    for edge in (-vmax, vmax):
        ax.axhline(edge, color="tab:red", ls="--", lw=0.8)
        ax.axvline(edge, color="tab:red", ls="--", lw=0.8)
    ax.set_xlabel("True radial velocity (m/s)")
    ax.set_ylabel("Apparent velocity (m/s)")
    ax.set_title(f"Velocity ambiguity: apparent velocity wraps every {2 * vmax:g} m/s")
    ax.grid(alpha=0.3)
    ax.legend()
    fig.tight_layout()
    return fig


def plot_doppler_resolution(cfg, pulse, separations_bins=(0.5, 1.0, 1.5, 2.0), phases=(0.0, np.pi / 2, np.pi),
                            window=None):
    """Two equal targets in the same range cell with different velocities."""
    bin_v = cfg.velocity_resolution
    up = 16
    fig, axes = plt.subplots(2, 2, figsize=(11, 7), sharey=True)
    colors = ("tab:blue", "tab:orange", "tab:green")
    w = slow_time_weights(cfg.n_pulses, window)
    for ax, d in zip(axes.ravel(), separations_bins):
        for ph, col in zip(phases, colors):
            z = _slow_time(cfg, pulse, [Target(3000.0, 0.0, 1.0, 0.0), Target(3000.0, d * bin_v, 1.0, ph)], 800)
            spec = np.abs(np.fft.fftshift(np.fft.fft(z * w, up * cfg.n_pulses)))
            f_bins = (np.arange(up * cfg.n_pulses) - up * cfg.n_pulses // 2) / up
            sel = (f_bins > -2.5) & (f_bins < d + 2.5)
            ax.plot(f_bins[sel], spec[sel] / z.size, color=col, lw=1.6, label=f"relative phase {ph / np.pi:g} $\\pi$")
        ax.axvline(0, color="k", ls=":", lw=0.8)
        ax.axvline(d, color="k", ls=":", lw=0.8)
        ax.set_title(f"velocity difference {d:g} bins = {d * bin_v:.2f} m/s")
        ax.set_xlabel("Doppler offset (bins)")
        ax.grid(alpha=0.3)
    axes[0, 0].set_ylabel("|FFT| / N$_p$")
    axes[1, 0].set_ylabel("|FFT| / N$_p$")
    axes[0, 0].legend(fontsize=8)
    fig.suptitle("Two equal targets in one range cell (dotted: true velocities)")
    fig.tight_layout()
    return fig
