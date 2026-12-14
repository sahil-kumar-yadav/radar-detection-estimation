"""Milestone 4 demo: range-Doppler processing, windows, scalloping, ambiguity. Saves figures.

Run from the repository root:

    python scripts/run_doppler_demo.py
"""

from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
for p in (REPO_ROOT, REPO_ROOT / "src"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import matplotlib

matplotlib.use("Agg")

import numpy as np

from configs.radar_config import DEFAULT_CONFIG as cfg
from configs.scenarios import radar_equation_scenario, snr_scenario
from radar.channel import simulate_observation
from radar.receiver import (
    doppler_mismatch_loss_db,
    doppler_snr_gain,
    estimate_targets,
    find_rd_peaks,
    output_noise_gain,
    output_snr_gain,
    peak_response,
    range_doppler_map,
    rd_noise_power,
    rd_peak_power,
)
from radar.transmitter import lfm_chirp
from radar.visualization import (
    plot_doppler_resolution,
    plot_doppler_windows,
    plot_gain_cascade,
    plot_range_doppler_map,
    plot_scalloping,
    plot_velocity_ambiguity,
    plot_window_comparison,
)

OUT = REPO_ROOT / "results" / "figures"
PFA = 1e-7


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    _, pulse = lfm_chirp(cfg.bandwidth, cfg.pulse_width, cfg.fs)
    npul = cfg.n_pulses

    print(f"Doppler bin = {cfg.doppler_resolution:.3f} Hz = {cfg.velocity_resolution:.3f} m/s;"
          f" unambiguous velocity +-{cfg.max_unambiguous_velocity:.1f} m/s")
    print(f"integration gain N_p = {npul} = {10 * np.log10(npul):.2f} dB; "
          f"total (rect/rect) = {10 * np.log10(output_snr_gain(pulse) * npul):.2f} dB")
    print("\nslow-time window: SNR gain | loss")
    for win in (None, "hamming", "hann", ("chebwin", 70)):
        print(f"  {str(win):18s} {doppler_snr_gain(npul, win):6.2f} | {doppler_mismatch_loss_db(npul, win):5.2f} dB")

    # ---- Main demo: weak targets, invisible after one matched filter ----
    sc = snr_scenario([-16.0, -20.0, -24.0])
    obs = simulate_observation(cfg, sc.targets, sc.noise_power)
    win = "hamming"
    rd, comp = range_doppler_map(obs.noisy, pulse, win, win)
    n_rd = rd_noise_power(sc.noise_power, pulse, win, win, npul)
    n_mf = output_noise_gain(pulse, win) * sc.noise_power
    peaks = find_rd_peaks(rd, n_rd, PFA)
    est = estimate_targets(rd, comp, peaks, fs=cfg.fs, prf=cfg.prf, wavelength=cfg.wavelength,
                           chirp_rate=cfg.chirp_rate, doppler_window=win)
    print(f"\nweak-target scenario, Hamming/Hamming: {len(peaks)} peaks (3 targets present)")
    print(f"  {'true R':>8} {'est R':>8} {'dR':>7} | {'true v':>7} {'est v':>7} {'dv':>7} | "
          f"{'MF dB':>6} {'FFT dB':>7} {'exp FFT':>8}")
    mf, fft_db, inp = [], [], []
    for e, t in zip(est, sc.targets):
        s_in = 10 * np.log10(t.amplitude ** 2 / sc.noise_power)
        s_mf = 10 * np.log10(t.amplitude ** 2 * peak_response(pulse, win) ** 2 / n_mf)
        exp = 10 * np.log10(rd_peak_power(t.amplitude, pulse, win, win, npul) / n_rd)
        inp.append(s_in); mf.append(s_mf); fft_db.append(e.snr_db)
        print(f"  {t.range_m:8.1f} {e.range_m:8.3f} {e.range_m - t.range_m:7.3f} | {t.velocity_mps:7.2f} "
              f"{e.velocity_mps:7.3f} {e.velocity_mps - t.velocity_mps:7.3f} | {s_mf:6.1f} {e.snr_db:7.1f} {exp:8.1f}")
    thr_mf = 10 * np.log10(np.log(1 / PFA))
    print(f"  single-pulse MF threshold (Pfa {PFA:g}): {thr_mf:.1f} dB -> targets below it before Doppler FFT")

    # ---- Radar-equation scenario: windows and dynamic range ----
    sr = radar_equation_scenario(cfg)
    obs_r = simulate_observation(cfg, sr.targets, sr.noise_power)
    maps = []
    print("\nradar-equation scenario: peaks above threshold for each window pair (3 real targets)")
    for title, rw, dw in (("rect / rect", None, None), ("Hamming / Hamming", "hamming", "hamming"),
                          ("Chebyshev 70 / Chebyshev 70", ("chebwin", 70), ("chebwin", 70))):
        rd_r, _ = range_doppler_map(obs_r.noisy, pulse, rw, dw)
        n_r = rd_noise_power(sr.noise_power, pulse, rw, dw, npul)
        pk = find_rd_peaks(rd_r, n_r, PFA)
        print(f"  {title:30s} {len(pk):4d} peaks")
        maps.append((title, rd_r, n_r, pk))

    # ---- Figures ----
    figures = {
        "m4_range_doppler_map.png": plot_range_doppler_map(
            rd, n_rd, cfg, peaks, sc.targets, title="Range-Doppler map, targets 16-24 dB below the noise per sample"),
        "m4_gain_cascade.png": plot_gain_cascade(inp, mf, fft_db, thr_mf),
        "m4_doppler_windows.png": plot_doppler_windows(cfg, pulse),
        "m4_scalloping.png": plot_scalloping(cfg),
        "m4_velocity_ambiguity.png": plot_velocity_ambiguity(cfg, pulse),
        "m4_doppler_resolution.png": plot_doppler_resolution(cfg, pulse),
        "m4_window_comparison.png": plot_window_comparison(maps, cfg, sr.targets),
    }
    print()
    for name, fig in figures.items():
        fig.savefig(OUT / name, dpi=130)
        print("saved", (OUT / name).relative_to(REPO_ROOT))


if __name__ == "__main__":
    main()
