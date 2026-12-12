"""Milestone 1 demo: generate the LFM pulse train and save all figures.

Run from the repository root:

    python scripts/run_waveform_demo.py
"""

from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
# Allow running without `pip install -e .`
for p in (REPO_ROOT, REPO_ROOT / "src"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import matplotlib

matplotlib.use("Agg")

from configs.radar_config import DEFAULT_CONFIG as cfg
from radar.transmitter import lfm_chirp, occupied_bandwidth, pulse_train
from radar.visualization import (
    plot_autocorrelation,
    plot_chirp_time_domain,
    plot_instantaneous_frequency,
    plot_pulse_train,
    plot_spectrogram,
    plot_spectrum,
)

OUT = REPO_ROOT / "results" / "figures"


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    print(cfg.summary())

    t, s = lfm_chirp(cfg.bandwidth, cfg.pulse_width, cfg.fs)
    train = pulse_train(s, cfg.pri, cfg.n_pulses, cfg.fs)
    print(f"\nPulse: {s.size} samples | train matrix: {train.shape} (pulses x samples per PRI)")
    print(f"99 % occupied bandwidth: {occupied_bandwidth(s, cfg.fs) / 1e6:.2f} MHz")

    figures = {
        "m1_chirp_time_domain.png": plot_chirp_time_domain(t, s),
        "m1_instantaneous_frequency.png": plot_instantaneous_frequency(t, s, cfg.fs, cfg.chirp_rate),
        "m1_spectrum.png": plot_spectrum(s, cfg.fs, cfg.bandwidth),
        "m1_spectrogram.png": plot_spectrogram(s, cfg.fs, cfg.pulse_width, cfg.bandwidth),
        "m1_pulse_train.png": plot_pulse_train(train, cfg.fs, cfg.pulse_width),
        "m1_autocorrelation.png": plot_autocorrelation(s, cfg.fs, cfg.bandwidth),
    }
    for name, fig in figures.items():
        fig.savefig(OUT / name, dpi=130)
        print("saved", (OUT / name).relative_to(REPO_ROOT))


if __name__ == "__main__":
    main()
