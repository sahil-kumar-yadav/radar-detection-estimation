"""Milestone 2 demo: simulate the three-target scenario and save all figures.

Run from the repository root:

    python scripts/run_channel_demo.py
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
from configs.scenarios import radar_equation_scenario
from radar.channel import demodulate_target_echo, simulate_observation
from radar.transmitter import lfm_pulse_at
from radar.visualization import (
    plot_data_matrix,
    plot_loss_vs_range,
    plot_noise_statistics,
    plot_received_pulse,
    plot_slow_time_phase,
)

OUT = REPO_ROOT / "results" / "figures"
TX_POWER_W, GAIN_DB, RCS_M2 = 1e3, 30.0, 1.0


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    scenario = radar_equation_scenario(cfg, tx_power_w=TX_POWER_W, antenna_gain_db=GAIN_DB, rcs_m2=RCS_M2)
    obs = simulate_observation(cfg, scenario.targets, scenario.noise_power)

    print(f"noise power (kTB*F, B = fs, F = 5 dB): {scenario.noise_power:.3e} W")
    print(f"{'range m':>8} {'v m/s':>7} {'f_D Hz':>8} {'delay us':>9} {'echo power W':>13} {'SNR dB':>7}")
    for t, s in zip(scenario.targets, scenario.target_snrs_db):
        print(f"{t.range_m:8.0f} {t.velocity_mps:7.1f} {t.doppler_hz(cfg.wavelength):8.1f} "
              f"{2 * t.range_m / 3e8 * 1e6:9.2f} {t.amplitude ** 2:13.3e} {s:7.2f}")
    print(f"data matrix: {obs.noisy.shape}")

    # Doppler check on target 1 (noise-free): recover f_D from the slow-time phase
    t1 = scenario.targets[0]
    fn = lambda u: lfm_pulse_at(u, cfg.bandwidth, cfg.pulse_width)
    z = demodulate_target_echo(obs.clean, t1, fn, cfg.pulse_width, cfg.fs, cfg.pri)
    slope = np.polyfit(np.arange(z.size), np.unwrap(np.angle(z)), 1)[0]
    print(f"target 1: f_D from phase slope = {slope / (2 * np.pi * cfg.pri):.2f} Hz "
          f"(theory {t1.doppler_hz(cfg.wavelength):.2f} Hz)")

    gain = 10 ** (GAIN_DB / 10)
    figures = {
        "m2_received_pulse.png": plot_received_pulse(obs, cfg),
        "m2_data_matrix.png": plot_data_matrix(obs, cfg),
        "m2_slow_time_phase.png": plot_slow_time_phase(z, cfg.pri, t1.doppler_hz(cfg.wavelength)),
        "m2_noise_statistics.png": plot_noise_statistics(),
        "m2_loss_vs_range.png": plot_loss_vs_range(
            cfg, scenario.noise_power, TX_POWER_W, gain, RCS_M2,
            marks=[(2000, "2 km"), (5000, "5 km"), (8000, "8 km")]),
    }
    for name, fig in figures.items():
        fig.savefig(OUT / name, dpi=130)
        print("saved", (OUT / name).relative_to(REPO_ROOT))


if __name__ == "__main__":
    main()
