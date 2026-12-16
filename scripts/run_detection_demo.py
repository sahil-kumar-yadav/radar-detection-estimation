"""Milestone 5 demo: Neyman-Pearson detection, ROC, energy vs matched filter, CA/OS-CFAR.

Run from the repository root:

    python scripts/run_detection_demo.py
"""

from __future__ import annotations

import sys
import time
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
for p in (REPO_ROOT, REPO_ROOT / "src"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import matplotlib

matplotlib.use("Agg")

import numpy as np
from scipy.optimize import brentq

from configs.radar_config import DEFAULT_CONFIG as cfg
from configs.scenarios import snr_scenario
from radar.channel import complex_awgn, simulate_observation
from radar.constants import SPEED_OF_LIGHT
from radar.detection import (
    CFARConfig,
    ca_cfar_pd_swerling1,
    calibrate_alpha,
    cfar_detect,
    design_alpha,
    detections_to_peaks,
    effective_training_cells,
    energy_detector_pd,
    fixed_threshold_detect,
    matched_filter_detector_pd,
    pd_nonfluctuating,
    pd_swerling1,
    required_snr_db,
)
from radar.receiver import range_doppler_map, rd_noise_power
from radar.transmitter import lfm_chirp
from radar.visualization import (
    plot_cfar_loss,
    plot_detector_comparison,
    plot_masking,
    plot_nonhomogeneous,
    plot_pd_vs_snr,
    plot_roc,
)

OUT = REPO_ROOT / "results" / "figures"
WIN = "hamming"
CROP = int(12_000.0 / (SPEED_OF_LIGHT / (2 * cfg.fs)))      # columns 0 .. 12 km
PFA_DEMO, PFA_CHECK = 1e-5, 1e-4
N_CAL, N_TEST = 40, 10
DR = SPEED_OF_LIGHT / (2 * cfg.fs)


def cell_monte_carlo(rng, snr_db, pfa, fluctuating=False, trials=200_000):
    """Measured Pd of the square-law detector on one cell (noise power 1)."""
    snr = 10 ** (snr_db / 10)
    thr = np.log(1.0 / pfa)
    if fluctuating:
        a = complex_awgn(trials, snr, rng)
    else:
        a = np.sqrt(snr) * np.exp(2j * np.pi * rng.random(trials))
    return float(np.mean(np.abs(a + complex_awgn(trials, 1.0, rng)) ** 2 > thr))


def score(peaks, targets, tol_cells=3, tol_bins=2):
    """(found, false): peaks within tolerance of a true target, and all other peaks."""
    dv = cfg.velocity_resolution
    found, used = 0, set()
    for t in targets:
        q0 = t.range_m / DR
        p0 = cfg.n_pulses // 2 + t.velocity_mps / dv
        for i, pk in enumerate(peaks):
            if i not in used and abs(pk.range_index - q0) <= tol_cells and abs(pk.doppler_index - p0) <= tol_bins:
                found += 1
                used.add(i)
                break
    return found, len(peaks) - len(used)


def noise_maps(rng, n):
    return [range_doppler_map(complex_awgn((cfg.n_pulses, cfg.samples_per_pri), 1.0, rng), PULSE, WIN, WIN)[0][:, :CROP]
            for _ in range(n)]


def main() -> None:
    global PULSE
    OUT.mkdir(parents=True, exist_ok=True)
    _, PULSE = lfm_chirp(cfg.bandwidth, cfg.pulse_width, cfg.fs)
    rng = np.random.default_rng(2024)
    t0 = time.time()

    # ---- 1. Detection theory ----
    print("required SNR [dB] in the cell:  Pd, Pfa -> constant | fluctuating")
    for pd in (0.5, 0.9, 0.99):
        for pfa in (1e-4, 1e-6, 1e-8):
            print(f"  Pd={pd:<5} Pfa={pfa:<6g} {required_snr_db(pd, pfa, 'swerling0'):6.2f} | "
                  f"{required_snr_db(pd, pfa, 'swerling1'):6.2f}")

    print("\ncell Monte Carlo (200000 trials): SNR dB, Pfa 1e-6 -> theory vs measured Pd")
    mc_pd = {}
    for pfa in (1e-4, 1e-6, 1e-8):
        pts = np.arange(10, 20, 1.5) if pfa == 1e-4 else np.arange(11, 21, 1.5)
        pts = pts + (0 if pfa == 1e-4 else 1 if pfa == 1e-6 else 2)
        mc_pd[pfa] = (pts, np.array([cell_monte_carlo(rng, s, pfa) for s in pts]))
    for pfa, (pts, meas) in mc_pd.items():
        th = pd_nonfluctuating(10 ** (pts / 10), pfa)
        print(f"  Pfa={pfa:g}: max |theory - measured| = {np.max(np.abs(th - meas)):.4f}")
    for fl in (False, True):
        s_db = 16.0
        th = float((pd_swerling1 if fl else pd_nonfluctuating)(10 ** (s_db / 10), 1e-4))
        print(f"  {'fluctuating' if fl else 'constant   '} 16 dB, Pfa 1e-4: theory {th:.4f}, "
              f"measured {cell_monte_carlo(rng, s_db, 1e-4, fl):.4f}")
    mc_roc = {}
    for s in (8.0, 11.0, 14.0, 17.0):
        pf = np.array([1e-1, 1e-2, 1e-3, 1e-4, 1e-5])
        mc_roc[s] = (pf, np.array([cell_monte_carlo(rng, s, p) for p in pf]))

    # energy detector against matched filter
    n_s, pfa_e = cfg.samples_per_pulse, 1e-6
    s_axis = np.linspace(-30, 5, 3501)
    pd_mf = matched_filter_detector_pd(10 ** (s_axis / 10), n_s, pfa_e)
    pd_en = energy_detector_pd(10 ** (s_axis / 10), n_s, pfa_e)
    need_mf, need_en = np.interp(0.9, pd_mf, s_axis), np.interp(0.9, pd_en, s_axis)
    print(f"\nN = {n_s}, Pfa = 1e-6, Pd = 0.9: input SNR per sample needed: matched filter {need_mf:.2f} dB, "
          f"energy detector {need_en:.2f} dB (difference {need_en - need_mf:.1f} dB)")

    # CFAR loss
    ref = required_snr_db(0.9, 1e-6, "swerling1")
    print("\nCA-CFAR loss at Pd=0.9, Pfa=1e-6 (fluctuating target), independent cells:")
    for n in (8, 16, 32, 64, 140, 324):
        s = brentq(lambda x: float(ca_cfar_pd_swerling1(10 ** (x / 10), n, 1e-6)) - 0.9, -10, 80)
        print(f"  N={n:<4} alpha={design_alpha(CFARConfig(), 1e-6, 'ca') if False else n * (1e-6 ** (-1 / n) - 1):7.2f}  loss {s - ref:5.2f} dB")

    # ---- 2. CFAR false-alarm control on noise-only maps ----
    c = CFARConfig()
    n_eff = effective_training_cells(c, PULSE, WIN, WIN, cfg.n_pulses)
    n_rd = rd_noise_power(1.0, PULSE, WIN, WIN, cfg.n_pulses)
    print(f"\nCFAR region: {c.n_train} training cells, effective independent cells N_eff = {n_eff:.1f}")
    cal = noise_maps(rng, N_CAL)
    test = noise_maps(rng, N_TEST)
    cells = sum(m.size for m in test)
    pfas = [PFA_CHECK, PFA_DEMO]
    a_ca = calibrate_alpha(cal, c, pfas, "ca")
    a_os = calibrate_alpha(cal, c, pfas, "os")
    print(f"noise-only maps: {N_TEST} maps, {cells} cells; measured Pfa / design Pfa ({PFA_CHECK:g}):")
    rows = {
        "fixed threshold (known noise)": lambda m: fixed_threshold_detect(m, n_rd, PFA_CHECK),
        "CA, design alpha (N cells)": lambda m: cfar_detect(m, c, PFA_CHECK, "ca").detections,
        "CA, alpha with N_eff": lambda m: cfar_detect(m, c, PFA_CHECK, "ca", n_eff=n_eff).detections,
        "CA, calibrated alpha": lambda m: cfar_detect(m, c, PFA_CHECK, "ca", alpha=a_ca[0]).detections,
        "OS, design alpha": lambda m: cfar_detect(m, c, PFA_CHECK, "os").detections,
        "OS, calibrated alpha": lambda m: cfar_detect(m, c, PFA_CHECK, "os", alpha=a_os[0]).detections,
    }
    for name, f in rows.items():
        k = sum(int(f(m).sum()) for m in test)
        print(f"  {name:32s} {k / cells / PFA_CHECK:5.2f}   ({k} false cells)")
    print(f"  alpha(1e-4): CA design {design_alpha(c, PFA_CHECK, 'ca'):.2f}, N_eff {design_alpha(c, PFA_CHECK, 'ca', n_eff=n_eff):.2f}, "
          f"calibrated {a_ca[0]:.2f};  OS design {design_alpha(c, PFA_CHECK, 'os'):.2f}, calibrated {a_os[0]:.2f}")
    alpha_ca, alpha_os = a_ca[1], a_os[1]
    print(f"  alpha(1e-5) calibrated: CA {alpha_ca:.2f}, OS {alpha_os:.2f}")

    # ---- 3. Non-homogeneous noise ----
    sc = snr_scenario([-14.0, -21.0, -4.0])
    obs = simulate_observation(cfg, sc.targets, 1.0, rng)
    x = obs.noisy.copy()
    step = 1600                                              # 6 km
    x[:, step:] += complex_awgn(x[:, step:].shape, 9.0, rng)  # noise power x10
    rd, _ = range_doppler_map(x, PULSE, WIN, WIN)
    rdc = rd[:, :CROP]
    power = np.abs(rdc) ** 2
    res_ca = cfar_detect(rdc, c, PFA_DEMO, "ca", alpha=alpha_ca)
    res_os = cfar_detect(rdc, c, PFA_DEMO, "os", alpha=alpha_os)
    fixed_lo = fixed_threshold_detect(rdc, n_rd, PFA_DEMO)
    fixed_hi = fixed_threshold_detect(rdc, 10 * n_rd, PFA_DEMO)
    print(f"\nnon-homogeneous noise (x10 beyond 6 km), Pfa {PFA_DEMO:g}, 3 targets "
          f"(map SNR about 26.6, 19.6 and 26.6 dB, each measured against the local noise floor):")
    print(f"  {'detector':32s} {'cells':>6} {'peaks':>6} {'found':>6} {'false':>6}")
    for name, det in (("fixed, set for quiet region", fixed_lo), ("fixed, set for noisy region", fixed_hi),
                      ("CA-CFAR (calibrated)", res_ca.detections), ("OS-CFAR (calibrated)", res_os.detections)):
        pk = detections_to_peaks(rdc, det)
        f, fa = score(pk, sc.targets)
        print(f"  {name:32s} {int(det.sum()):6d} {len(pk):6d} {f:6d} {fa:6d}")
        if fa < 20:
            where = [(round(k.range_index * DR), k.doppler_index - cfg.n_pulses // 2, round(k.snr_db, 1)) for k in pk]
            print("      peaks (range m, Doppler bin, dB):", where)
    thr_lo = np.full(CROP, n_rd * np.log(1 / PFA_DEMO))
    thr_hi = np.full(CROP, 10 * n_rd * np.log(1 / PFA_DEMO))

    # ---- 4. Masking by a nearby strong target ----
    sc2 = snr_scenario([-2.0, -17.0], geometry=[(3000.0, 9.375), (3030.0, 9.375)])
    obs2 = simulate_observation(cfg, sc2.targets, 1.0, rng)
    rd2, _ = range_doppler_map(obs2.noisy, PULSE, WIN, WIN)
    rd2c = rd2[:, :CROP]
    r_ca = cfar_detect(rd2c, c, PFA_DEMO, "ca", alpha=alpha_ca)
    r_os = cfar_detect(rd2c, c, PFA_DEMO, "os", alpha=alpha_os)
    print("\nmasking: strong target (3000 m) and weak target (3030 m, 8 cells away, same Doppler row)")
    row = cfg.n_pulses // 2 + 8
    q_w = int(round(3030 / DR))
    for name, res in (("fixed (known noise)", None), ("CA-CFAR", r_ca), ("OS-CFAR", r_os)):
        det = fixed_threshold_detect(rd2c, n_rd, PFA_DEMO) if res is None else res.detections
        pk = detections_to_peaks(rd2c, det)
        f, fa = score(pk, sc2.targets)
        thr_w = (n_rd * np.log(1 / PFA_DEMO)) if res is None else res.threshold[row, q_w]
        print(f"  {name:20s} found {f} of 2, false peaks {fa}; threshold at the weak target "
              f"{10 * np.log10(thr_w / n_rd):5.1f} dB, weak target power {10 * np.log10(np.abs(rd2c[row, q_w]) ** 2 / n_rd):5.1f} dB")

    # ---- Figures ----
    q = np.arange(808 - 40, 808 + 60)
    figures = {
        "m5_roc.png": plot_roc(mc=mc_roc),
        "m5_pd_vs_snr.png": plot_pd_vs_snr(mc=mc_pd),
        "m5_detectors.png": plot_detector_comparison(n_s, pfa_e),
        "m5_cfar_loss.png": plot_cfar_loss(),
        "m5_nonhomogeneous.png": plot_nonhomogeneous(
            power / n_rd,
            {"fixed, set for quiet region": thr_lo / n_rd, "fixed, set for noisy region": thr_hi / n_rd,
             "CA-CFAR": res_ca.threshold / n_rd, "OS-CFAR": res_os.threshold / n_rd},
            cfg.fs, [t.range_m for t in sc.targets], noise_step_m=step * DR),
        "m5_masking.png": plot_masking(
            q * DR, np.abs(rd2c[row, q]) ** 2 / n_rd, r_ca.threshold[row, q] / n_rd, r_os.threshold[row, q] / n_rd,
            [3000.0, 3030.0]),
    }
    print()
    for name, fig in figures.items():
        fig.savefig(OUT / name, dpi=130)
        print("saved", (OUT / name).relative_to(REPO_ROOT))
    print(f"\n(run time {time.time() - t0:.0f} s)")


if __name__ == "__main__":
    main()
