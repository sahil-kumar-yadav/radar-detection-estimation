"""Plots for statistical detection and CFAR (Milestone 5)."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np

from radar.constants import SPEED_OF_LIGHT
from radar.detection import (
    ca_cfar_pd_swerling1,
    energy_detector_pd,
    matched_filter_detector_pd,
    pd_nonfluctuating,
    pd_swerling1,
    required_snr_db,
    roc_curve,
)

_COL = ["tab:blue", "tab:orange", "tab:green", "tab:red", "tab:purple"]


def plot_roc(snrs_db=(8.0, 11.0, 14.0, 17.0), mc=None):
    """ROC curves (log Pfa axis). ``mc`` = dict snr_db -> (pfa array, pd array) of Monte Carlo points."""
    fig, ax = plt.subplots(figsize=(8, 5.2))
    for s, c in zip(snrs_db, _COL):
        pfa, pd0 = roc_curve(s, "swerling0")
        _, pd1 = roc_curve(s, "swerling1")
        ax.semilogx(pfa, pd0, color=c, lw=2, label=f"{s:g} dB, constant target")
        ax.semilogx(pfa, pd1, color=c, lw=1.3, ls="--", label=f"{s:g} dB, fluctuating")
        if mc and s in mc:
            ax.semilogx(mc[s][0], mc[s][1], "o", color="k", ms=4, zorder=5)
    ax.plot([], [], "ko", ms=4, label="Monte Carlo")
    ax.set_xlabel("False alarm probability $P_{fa}$")
    ax.set_ylabel("Detection probability $P_d$")
    ax.set_title("ROC curves of the square-law detector")
    ax.set_ylim(0, 1.02)
    ax.grid(alpha=0.3, which="both")
    ax.legend(fontsize=7, ncol=2, loc="lower right")
    fig.tight_layout()
    return fig


def plot_pd_vs_snr(pfas=(1e-4, 1e-6, 1e-8), mc=None):
    """Pd against SNR for both target models. ``mc`` = dict pfa -> (snr_db array, pd array)."""
    snr_db = np.linspace(0, 26, 300)
    snr = 10 ** (snr_db / 10)
    fig, ax = plt.subplots(figsize=(8.5, 5.2))
    for pfa, c in zip(pfas, _COL):
        ax.plot(snr_db, pd_nonfluctuating(snr, pfa), color=c, lw=2, label=f"constant, $P_{{fa}}$={pfa:g}")
        ax.plot(snr_db, pd_swerling1(snr, pfa), color=c, lw=1.3, ls="--", label=f"fluctuating, $P_{{fa}}$={pfa:g}")
        if mc and pfa in mc:
            ax.plot(mc[pfa][0], mc[pfa][1], "o", color="k", ms=4, zorder=5)
    ax.plot([], [], "ko", ms=4, label="Monte Carlo (constant target)")
    ax.axhline(0.9, color="gray", lw=0.8, ls=":")
    ax.set_xlabel("SNR in the cell (dB)")
    ax.set_ylabel("Detection probability $P_d$")
    ax.set_title("Detection probability against SNR")
    ax.grid(alpha=0.3)
    ax.legend(fontsize=7, loc="lower right")
    fig.tight_layout()
    return fig


def plot_detector_comparison(n_samples: int = 400, pfa: float = 1e-6):
    """Energy detector against matched-filter detector on the same N samples."""
    s_db = np.linspace(-24, 0, 300)
    s = 10 ** (s_db / 10)
    fig, ax = plt.subplots(figsize=(8, 5))
    pd_mf = matched_filter_detector_pd(s, n_samples, pfa)
    pd_en = energy_detector_pd(s, n_samples, pfa)
    ax.plot(s_db, pd_mf, lw=2, label="matched filter (coherent)")
    ax.plot(s_db, pd_en, lw=2, label="energy detector (non-coherent)")
    ax.axhline(0.9, color="gray", lw=0.8, ls=":")
    need = lambda f: np.interp(0.9, f, s_db)
    ax.axvline(need(pd_mf), color="tab:blue", lw=0.8, ls=":")
    ax.axvline(need(pd_en), color="tab:orange", lw=0.8, ls=":")
    ax.set_xlabel(f"Input SNR per sample (dB), N = {n_samples} samples")
    ax.set_ylabel("Detection probability $P_d$")
    ax.set_title(f"Why we correlate: matched filter against energy detector ($P_{{fa}}$ = {pfa:g})")
    ax.grid(alpha=0.3)
    ax.legend(loc="lower right")
    fig.tight_layout()
    return fig


def plot_cfar_loss(pfa: float = 1e-6, n_list=(8, 16, 32, 140), loss_pd: float = 0.9):
    """Left: Pd curves of CA-CFAR for several N (fluctuating target). Right: CFAR loss against N."""
    snr_db = np.linspace(5, 35, 400)
    snr = 10 ** (snr_db / 10)
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(12, 4.8))
    a1.plot(snr_db, pd_swerling1(snr, pfa), "k", lw=2, label="fixed threshold (known noise)")
    for n, c in zip(n_list, _COL):
        a1.plot(snr_db, ca_cfar_pd_swerling1(snr, n, pfa), color=c, lw=1.5, label=f"CA-CFAR, N = {n}")
    a1.axhline(loss_pd, color="gray", lw=0.8, ls=":")
    a1.set_xlabel("SNR (dB)")
    a1.set_ylabel("$P_d$")
    a1.set_title(f"Fluctuating target, $P_{{fa}}$ = {pfa:g}")
    a1.grid(alpha=0.3)
    a1.legend(fontsize=8, loc="lower right")
    ns = np.arange(4, 201)
    ref = required_snr_db(loss_pd, pfa, "swerling1")
    loss = []
    for n in ns:
        f = lambda s_db: float(ca_cfar_pd_swerling1(10 ** (s_db / 10), int(n), pfa)) - loss_pd
        from scipy.optimize import brentq
        loss.append(brentq(f, -10, 80) - ref)
    a2.semilogx(ns, loss, lw=2)
    a2.set_xlabel("Number of training cells N")
    a2.set_ylabel(f"CFAR loss at $P_d$ = {loss_pd:g} (dB)")
    a2.set_title("Price of not knowing the noise level")
    a2.grid(alpha=0.3, which="both")
    fig.tight_layout()
    return fig


def _range_axis_km(n, fs):
    return np.arange(n) * SPEED_OF_LIGHT / (2 * fs) / 1e3


def plot_nonhomogeneous(power, thresholds: dict, fs, true_ranges_m=(), detections=None, noise_step_m=None):
    """Range profile (maximum over Doppler) with each detector's threshold (mean over Doppler)."""
    r = _range_axis_km(power.shape[1], fs)
    fig, ax = plt.subplots(figsize=(11, 5))
    ax.plot(r, 10 * np.log10(power.max(axis=0) + 1e-12), color="0.6", lw=0.7, label="power (max over Doppler)")
    styles = {"fixed, set for quiet region": ("tab:red", "--"), "fixed, set for noisy region": ("tab:purple", "--"),
              "CA-CFAR": ("tab:blue", "-"), "OS-CFAR": ("tab:green", "-")}
    for name, thr in thresholds.items():
        col, ls = styles.get(name, ("k", "-"))
        t = thr if np.ndim(thr) == 1 else thr.mean(axis=0)
        ax.plot(r, 10 * np.log10(np.broadcast_to(t, r.shape)), color=col, ls=ls, lw=1.6, label=name)
    for rm in true_ranges_m:
        ax.plot(rm / 1e3, 10 * np.log10(power.max(axis=0)[int(round(rm / (SPEED_OF_LIGHT / (2 * fs))))] + 1e-12),
                "o", mfc="none", mec="k", ms=12, mew=1.5)
    if noise_step_m:
        ax.axvline(noise_step_m / 1e3, color="k", ls=":", lw=1)
        ax.text(noise_step_m / 1e3 + 0.1, ax.get_ylim()[0] + 2, "noise ×10", fontsize=8)
    ax.set_xlabel("Range (km)")
    ax.set_ylabel("dB (re. quiet-region noise at the map output)")
    ax.set_title("Noise level changes 10 dB at 6 km: a fixed threshold cannot be right on both sides")
    ax.grid(alpha=0.3)
    ax.legend(fontsize=8, loc="upper left", ncol=2)
    fig.tight_layout()
    return fig


def plot_masking(r_m, power_row, thr_ca, thr_os, true_ranges_m=(), label_ca="CA-CFAR", label_os="OS-CFAR"):
    """Zoom on one Doppler row with a strong target near a weaker one."""
    fig, ax = plt.subplots(figsize=(10, 4.8))
    ax.plot(r_m, 10 * np.log10(power_row + 1e-12), "k", lw=1.2, label="power")
    ax.plot(r_m, 10 * np.log10(thr_ca), color="tab:blue", lw=2, label=label_ca)
    ax.plot(r_m, 10 * np.log10(thr_os), color="tab:green", lw=2, label=label_os)
    for rm in true_ranges_m:
        ax.axvline(rm, color="tab:red", ls=":", lw=1)
    ax.set_xlabel("Range (m)")
    ax.set_ylabel("dB re. noise")
    ax.set_title("Masking: an interfering target in the training cells raises the CA threshold, OS ignores it")
    ax.grid(alpha=0.3)
    ax.legend(fontsize=8, loc="upper right")
    fig.tight_layout()
    return fig
