"""Signal-level plots used from Milestone 1 onwards.

Each function returns the Matplotlib ``Figure`` so callers can show or save it.
"""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from scipy import signal as sp_signal

from radar.transmitter.waveform import instantaneous_frequency, power_spectrum_db


def plot_chirp_time_domain(t: np.ndarray, s: np.ndarray):
    """Real part, imaginary part and magnitude of a complex pulse."""
    t_us = t * 1e6
    fig, axes = plt.subplots(3, 1, figsize=(9, 7), sharex=True)
    axes[0].plot(t_us, s.real, color="tab:blue", lw=1.0)
    axes[0].set_ylabel("Real  (I)")
    axes[1].plot(t_us, s.imag, color="tab:orange", lw=1.0)
    axes[1].set_ylabel("Imag  (Q)")
    axes[2].plot(t_us, np.abs(s), color="tab:green", lw=1.5)
    axes[2].set_ylabel("Magnitude")
    axes[2].set_ylim(0, 1.2 * max(np.abs(s).max(), 1e-12))
    axes[2].set_xlabel("Time (us)")
    for ax in axes:
        ax.grid(alpha=0.3)
    axes[0].set_title("LFM chirp, time domain (complex baseband)")
    fig.tight_layout()
    return fig


def plot_instantaneous_frequency(t: np.ndarray, s: np.ndarray, fs: float, chirp_rate: float):
    """Measured instantaneous frequency against the theoretical line f = k t."""
    f_meas = instantaneous_frequency(s, fs)
    t_mid = 0.5 * (t[:-1] + t[1:])
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.plot(t_mid * 1e6, f_meas / 1e6, lw=3, color="tab:blue", label="measured (phase difference)")
    ax.plot(t * 1e6, chirp_rate * t / 1e6, "--", lw=1.5, color="tab:red", label=r"theory  $f = k\,t$")
    ax.set_xlabel("Time (us)")
    ax.set_ylabel("Instantaneous frequency (MHz)")
    ax.set_title("Instantaneous frequency of the LFM pulse")
    ax.grid(alpha=0.3)
    ax.legend()
    fig.tight_layout()
    return fig


def plot_spectrum(s: np.ndarray, fs: float, bandwidth: float):
    """Power spectrum in dB with the nominal band edges +/- B/2 marked."""
    freqs, p_db = power_spectrum_db(s, fs)
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.plot(freqs / 1e6, p_db, color="tab:purple")
    for edge in (-bandwidth / 2, bandwidth / 2):
        ax.axvline(edge / 1e6, color="tab:red", ls="--", lw=1)
    ax.set_xlim(-fs / 2e6, fs / 2e6)
    ax.set_ylim(-60, 5)
    ax.set_xlabel("Frequency (MHz)")
    ax.set_ylabel("Power (dB, normalised)")
    ax.set_title("Spectrum of the LFM pulse (dashed lines: $\\pm B/2$)")
    ax.grid(alpha=0.3)
    fig.tight_layout()
    return fig


def plot_spectrogram(s: np.ndarray, fs: float, pulse_width: float, bandwidth: float):
    """Time-frequency view: the chirp appears as a straight diagonal ridge."""
    nperseg = 64
    f, tt, sxx = sp_signal.spectrogram(
        s, fs=fs, window="hann", nperseg=nperseg, noverlap=nperseg - 2,
        nfft=256, return_onesided=False, mode="psd", detrend=False,
    )
    f = np.fft.fftshift(f)
    sxx = np.fft.fftshift(sxx, axes=0)
    sxx_db = 10 * np.log10(sxx / sxx.max() + 1e-12)
    fig, ax = plt.subplots(figsize=(8, 4.5))
    mesh = ax.pcolormesh((tt - pulse_width / 2) * 1e6, f / 1e6, sxx_db,
                         shading="auto", vmin=-40, vmax=0, cmap="viridis")
    fig.colorbar(mesh, ax=ax, label="dB")
    ax.set_xlabel("Time (us)")
    ax.set_ylabel("Frequency (MHz)")
    ax.set_title(f"Spectrogram of the LFM pulse (B = {bandwidth / 1e6:g} MHz)")
    fig.tight_layout()
    return fig


def plot_pulse_train(train: np.ndarray, fs: float, pulse_width: float, n_show: int = 4):
    """Magnitude of the first ``n_show`` pulses of the train, with PRI and T marked."""
    n_show = min(n_show, train.shape[0])
    samples_per_pri = train.shape[1]
    pri = samples_per_pri / fs
    stream = train[:n_show].ravel()
    t_us = np.arange(stream.size) / fs * 1e6
    fig, ax = plt.subplots(figsize=(10, 4))
    ax.plot(t_us, np.abs(stream), color="tab:green", lw=1.2)
    ax.fill_between(t_us, 0, np.abs(stream), color="tab:green", alpha=0.3)
    ax.set_ylim(0, 1.5)
    ax.set_xlabel("Time (us)")
    ax.set_ylabel("|s(t)|")
    ax.set_title(f"Pulse train (first {n_show} of {train.shape[0]} pulses)")
    # PRI arrow between the starts of the first two pulses
    if n_show >= 2:
        ax.annotate("", xy=(pri * 1e6, 1.25), xytext=(0, 1.25),
                    arrowprops=dict(arrowstyle="<->", color="tab:red"))
        ax.text(pri * 1e6 / 2, 1.3, f"PRI = {pri * 1e6:g} us", ha="center", color="tab:red")
    ax.text(pulse_width * 1e6 / 2, 1.08, f"T = {pulse_width * 1e6:g} us", ha="center",
            color="tab:blue")
    ax.grid(alpha=0.3)
    fig.tight_layout()
    return fig


def plot_autocorrelation(s: np.ndarray, fs: float, bandwidth: float):
    """Normalised autocorrelation magnitude: preview of pulse compression."""
    r = np.correlate(s, s, mode="full")
    r = np.abs(r) / np.abs(r).max()
    lags_us = (np.arange(r.size) - (s.size - 1)) / fs * 1e6
    r_db = 20 * np.log10(r + 1e-6)
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
    axes[0].plot(lags_us, r_db, color="tab:red")
    axes[0].set_ylim(-60, 3)
    axes[0].set_xlabel("Lag (us)")
    axes[0].set_ylabel("|R(lag)| (dB)")
    axes[0].set_title("Autocorrelation of the chirp")
    axes[0].grid(alpha=0.3)
    zoom = np.abs(lags_us) <= 5.0 / (bandwidth / 1e6)
    axes[1].plot(lags_us[zoom] * 1e3, r[zoom], "o-", color="tab:red", ms=4)
    axes[1].axvline(1e3 / (bandwidth / 1e6), color="k", ls=":", lw=1)
    axes[1].axvline(-1e3 / (bandwidth / 1e6), color="k", ls=":", lw=1, label=r"$\pm 1/B$")
    axes[1].set_xlabel("Lag (ns)")
    axes[1].set_ylabel("|R(lag)| (linear)")
    axes[1].set_title("Zoom around zero lag")
    axes[1].grid(alpha=0.3)
    axes[1].legend()
    fig.tight_layout()
    return fig
