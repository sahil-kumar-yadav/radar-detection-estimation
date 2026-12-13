"""Milestone 3 demo: pulse-compress the three-target scenario and save all figures.

Run from the repository root:

    python scripts/run_receiver_demo.py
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
from scipy import signal as sp_signal

from configs.radar_config import DEFAULT_CONFIG as cfg
from configs.scenarios import radar_equation_scenario
from radar.channel import simulate_echoes, simulate_observation
from radar.constants import SPEED_OF_LIGHT
from radar.receiver import (
    estimate_ranges,
    interpolate_fft,
    mismatch_loss_db,
    output_noise_gain,
    output_snr_gain,
    peak_response,
    pulse_compress,
)
from radar.target import Target
from radar.transmitter import lfm_chirp, lfm_pulse_at
from radar.visualization import (
    plot_mainlobe,
    plot_noise_after_mf,
    plot_pulse_compression,
    plot_resolution,
    plot_windows,
)

OUT = REPO_ROOT / "results" / "figures"


def mainlobe_stats(pulse, window):
    """-3 dB width, first-null half-width [m] and peak sidelobe level [dB] of one compressed target."""
    pf = lambda u: lfm_pulse_at(u, cfg.bandwidth, cfg.pulse_width)
    x = simulate_echoes(pf, cfg.pulse_width, [Target(3000.0)], cfg.fs, cfg.pri, 1, cfg.wavelength)
    up = 16
    y = np.abs(interpolate_fft(pulse_compress(x, pulse, window)[0], up))
    y /= y.max()
    k = int(np.argmax(y))
    above = np.where(y > 1 / np.sqrt(2))[0]
    width_m = (above[-1] - above[0]) / up * SPEED_OF_LIGHT / (2 * cfg.fs)
    minima = sp_signal.argrelmin(y[k : k + 8 * up])[0]
    null_m = minima[0] / up * SPEED_OF_LIGHT / (2 * cfg.fs)
    psl = 20 * np.log10(y[k + minima[0] : k + 80 * up].max())
    return width_m, null_m, psl


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    _, pulse = lfm_chirp(cfg.bandwidth, cfg.pulse_width, cfg.fs)
    n = pulse.size
    sc = radar_equation_scenario(cfg)
    obs = simulate_observation(cfg, sc.targets, sc.noise_power)

    print(f"matched filter gain N = {output_snr_gain(pulse):.0f} ({10 * np.log10(output_snr_gain(pulse)):.2f} dB)")
    print("\nsingle compressed target: -3 dB width | first null | peak sidelobe | SNR loss")
    for win in (None, "hamming", "hann"):
        w, nl, psl = mainlobe_stats(pulse, win)
        print(f"  {str(win):8s} {w:6.2f} m | {nl:6.2f} m | {psl:6.1f} dB | {mismatch_loss_db(pulse, win):5.2f} dB")

    for win in (None, "hamming"):
        n_out = output_noise_gain(pulse, win) * sc.noise_power
        y = pulse_compress(obs.noisy, pulse, win)[0]
        est = estimate_ranges(y, cfg.fs, n_out, 1e-6)
        print(f"\nwindow = {win}: {len(est)} peaks above the threshold (3 targets present)")
        if len(est) == 3:
            print(f"  {'true R m':>9} {'est R m':>9} {'error m':>8} {'peak SNR dB':>12} {'expected dB':>12}")
            for e, t in zip(est, sc.targets):
                exp_db = 10 * np.log10(t.amplitude ** 2 * peak_response(pulse, win) ** 2 / n_out)
                print(f"  {t.range_m:9.1f} {e.range_m:9.3f} {e.range_m - t.range_m:8.3f} "
                      f"{e.peak_snr_db:12.1f} {exp_db:12.1f}")

    figures = {
        "m3_pulse_compression.png": plot_pulse_compression(obs, cfg, pulse),
        "m3_mainlobe.png": plot_mainlobe(cfg, pulse),
        "m3_resolution.png": plot_resolution(cfg, pulse),
        "m3_windows.png": plot_windows(cfg, pulse),
        "m3_noise_after_mf.png": plot_noise_after_mf(cfg, pulse),
    }
    print()
    for name, fig in figures.items():
        fig.savefig(OUT / name, dpi=130)
        print("saved", (OUT / name).relative_to(REPO_ROOT))


if __name__ == "__main__":
    main()
