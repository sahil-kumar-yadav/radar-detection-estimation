"""Constant false alarm rate (CFAR) detectors on a range-Doppler power map (Milestone 5).

For every cell under test (CUT) the noise level is estimated from *training cells*
around it, excluding a block of *guard cells* that may contain the target's own
leakage. The CUT is declared a detection when its power exceeds ``alpha`` times the
estimate. ``alpha`` depends only on the number of training cells and the wanted
false-alarm probability, which is what makes the false-alarm rate constant.

* CA-CFAR: estimate = mean of the training cells.
* OS-CFAR: estimate = k-th smallest training cell (order statistic).

The map is treated as periodic in Doppler and mirrored at the range edges (the
mirrored cells are correlated with real ones, so edge cells are only approximately CFAR).
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from scipy import ndimage, optimize, signal

from radar.receiver.doppler_processing import RDPeak, slow_time_weights
from radar.receiver.matched_filter import matched_filter_taps


@dataclass(frozen=True)
class CFARConfig:
    """Half-sizes of the guard and training regions, in cells.

    Training region: the rectangle of half-size ``(train_doppler, train_range)``
    around the CUT, without the rectangle of half-size ``(guard_doppler, guard_range)``.
    """

    guard_range: int = 3
    guard_doppler: int = 2
    train_range: int = 12
    train_doppler: int = 3

    def __post_init__(self):
        if min(self.guard_range, self.guard_doppler) < 0:
            raise ValueError("guard sizes must be >= 0")
        if self.train_range <= self.guard_range or self.train_doppler < self.guard_doppler:
            raise ValueError("training region must be larger than the guard region")

    @property
    def footprint(self) -> np.ndarray:
        """Boolean (doppler, range) mask of the training cells."""
        td, tr, gd, gr = self.train_doppler, self.train_range, self.guard_doppler, self.guard_range
        m = np.ones((2 * td + 1, 2 * tr + 1), dtype=bool)
        m[td - gd : td + gd + 1, tr - gr : tr + gr + 1] = False
        return m

    @property
    def n_train(self) -> int:
        return int(self.footprint.sum())


# ----------------------------------------------------------------------------
# Threshold multipliers
# ----------------------------------------------------------------------------
def ca_cfar_alpha(n_train: int, pfa: float) -> float:
    """alpha = N (Pfa^(-1/N) - 1): exact for N independent exponential training cells."""
    if not 0.0 < pfa < 1.0:
        raise ValueError("pfa must be in (0, 1)")
    return float(n_train * (pfa ** (-1.0 / n_train) - 1.0))


def _os_log_pfa(alpha: float, n_train: int, k: int) -> float:
    i = np.arange(k)
    return float(np.sum(np.log((n_train - i) / (n_train - i + alpha))))


def os_cfar_pfa(alpha: float, n_train: int, k: int) -> float:
    """Pfa of OS-CFAR: prod_{i=0}^{k-1} (N - i) / (N - i + alpha)."""
    return float(np.exp(_os_log_pfa(alpha, n_train, k)))


def os_cfar_alpha(n_train: int, k: int, pfa: float) -> float:
    """Solve ``os_cfar_pfa(alpha) = pfa`` for alpha."""
    if not 1 <= k <= n_train:
        raise ValueError("k must be in [1, n_train]")
    if not 0.0 < pfa < 1.0:
        raise ValueError("pfa must be in (0, 1)")
    f = lambda la: _os_log_pfa(np.exp(la), n_train, k) - np.log(pfa)
    return float(np.exp(optimize.brentq(f, -10.0, 40.0, xtol=1e-12)))


def effective_training_cells(cfg: CFARConfig, pulse: np.ndarray, range_window=None, doppler_window=None,
                             n_pulses: int = 64) -> float:
    """Number of *independent* training cells, accounting for the correlation of the map.

    Noise in neighbouring cells of the range-Doppler map is correlated (the filters are
    not orthogonal on a sampled grid). Matching the variance of the training mean to that
    of ``N_eff`` independent cells gives ``N_eff = N^2 / sum_ij |rho_ij|^2``, where the
    complex correlation is separable, ``rho = r_R(dq) r_D(dp)``:
    ``r_R`` is the normalised autocorrelation of the filter taps and ``r_D`` the DFT of
    ``w^2`` (both for the windows used to build the map).
    """
    h = matched_filter_taps(pulse, range_window)
    ac = np.correlate(h, h, mode="full")            # lag -(N-1) .. N-1 (conjugated on the 2nd argument)
    ac = ac / ac[len(h) - 1]
    centre = len(h) - 1
    w2 = slow_time_weights(n_pulses, doppler_window) ** 2
    fp = cfg.footprint.astype(float)
    td, tr = cfg.train_doppler, cfg.train_range
    pairs = signal.fftconvolve(fp, fp[::-1, ::-1])  # number of cell pairs for each lag
    lags_d = np.arange(-2 * td, 2 * td + 1)
    lags_r = np.arange(-2 * tr, 2 * tr + 1)
    r_r = np.abs(ac[centre + lags_r])
    r_d = np.abs(np.array([np.sum(w2 * np.exp(2j * np.pi * l * np.arange(n_pulses) / n_pulses)) for l in lags_d]) / w2.sum())
    total = float(np.sum(pairs * np.outer(r_d, r_r) ** 2))
    n = cfg.n_train
    return n * n / total


def ca_cfar_pd_swerling1(snr, n_train: int, pfa: float):
    """Pd of CA-CFAR for a Rayleigh target: (1 + alpha / (N (1 + snr)))^(-N)."""
    a = ca_cfar_alpha(n_train, pfa)
    return (1.0 + a / (n_train * (1.0 + np.asarray(snr, dtype=float)))) ** (-n_train)


# ----------------------------------------------------------------------------
# Detectors
# ----------------------------------------------------------------------------
@dataclass(frozen=True)
class CFARResult:
    detections: np.ndarray      # boolean map, same shape as the power map
    threshold: np.ndarray       # power threshold per cell
    alpha: float
    n_train: int


def _pad(power: np.ndarray, cfg: CFARConfig) -> np.ndarray:
    """Periodic padding along Doppler (axis 0), mirror padding along range (axis 1)."""
    td, tr = cfg.train_doppler, cfg.train_range
    p = np.pad(power, ((td, td), (0, 0)), mode="wrap")
    return np.pad(p, ((0, 0), (tr, tr)), mode="reflect")


def _crop(x: np.ndarray, cfg: CFARConfig) -> np.ndarray:
    td, tr = cfg.train_doppler, cfg.train_range
    return x[td : x.shape[0] - td, tr : x.shape[1] - tr]


def noise_estimate_map(power: np.ndarray, cfg: CFARConfig, kind: str = "ca", k: int | None = None) -> np.ndarray:
    """Local noise estimate of every cell: training mean (CA) or k-th smallest training cell (OS)."""
    fp = cfg.footprint
    n = int(fp.sum())
    padded = _pad(power, cfg)
    if kind == "ca":
        return _crop(ndimage.correlate(padded, fp.astype(float) / n, mode="constant"), cfg)
    if kind == "os":
        k = int(round(0.75 * n)) if k is None else int(k)
        return _crop(ndimage.rank_filter(padded, rank=k - 1, footprint=fp, mode="constant"), cfg)
    raise ValueError("kind must be 'ca' or 'os'")


def design_alpha(cfg: CFARConfig, pfa: float, kind: str = "ca", k: int | None = None,
                 n_eff: float | None = None) -> float:
    """Threshold multiplier from theory (independent cells); ``n_eff`` is used for CA only."""
    n = cfg.n_train
    if kind == "ca":
        return ca_cfar_alpha(n if n_eff is None else n_eff, pfa)
    k = int(round(0.75 * n)) if k is None else int(k)
    return os_cfar_alpha(n, k, pfa)


def calibrate_alpha(noise_maps, cfg: CFARConfig, pfa, kind: str = "ca", k: int | None = None):
    """Monte Carlo alpha: the (1 - Pfa) quantile of power / noise estimate over noise-only maps.

    Needs about ``100 / pfa`` cells in total for a few-percent accuracy. Valid for any
    correlation structure, because it uses the map's own statistics.
    """
    ratios = []
    for m in noise_maps:
        power = np.abs(m) ** 2 if np.iscomplexobj(m) else np.asarray(m, dtype=float)
        ratios.append((power / noise_estimate_map(power, cfg, kind, k)).ravel())
    q = np.quantile(np.concatenate(ratios), 1.0 - np.atleast_1d(np.asarray(pfa, dtype=float)))
    return float(q[0]) if np.isscalar(pfa) else q


def ca_threshold_map(power: np.ndarray, cfg: CFARConfig, pfa: float, n_eff: float | None = None) -> tuple[np.ndarray, float]:
    alpha = design_alpha(cfg, pfa, "ca", n_eff=n_eff)
    return alpha * noise_estimate_map(power, cfg, "ca"), alpha


def os_threshold_map(power: np.ndarray, cfg: CFARConfig, pfa: float, k: int | None = None) -> tuple[np.ndarray, float]:
    alpha = design_alpha(cfg, pfa, "os", k)
    return alpha * noise_estimate_map(power, cfg, "os", k), alpha


def cfar_detect(
    rd: np.ndarray, cfg: CFARConfig = CFARConfig(), pfa: float = 1e-6, kind: str = "ca", k: int | None = None,
    n_eff: float | None = None, alpha: float | None = None,
) -> CFARResult:
    """Detect on a complex range-Doppler map ``rd`` (or a real power map).

    ``alpha`` overrides the theoretical multiplier (use :func:`calibrate_alpha`).
    ``n_eff`` (from :func:`effective_training_cells`) replaces the number of training
    cells in the CA formula when the map's noise is correlated between cells.
    """
    power = np.abs(rd) ** 2 if np.iscomplexobj(rd) else np.asarray(rd, dtype=float)
    if alpha is None:
        alpha = design_alpha(cfg, pfa, kind, k, n_eff)
    thr = alpha * noise_estimate_map(power, cfg, kind, k)
    return CFARResult(power > thr, thr, alpha, cfg.n_train)


def fixed_threshold_detect(rd: np.ndarray, noise_power_rd: float, pfa: float) -> np.ndarray:
    """The M3/M4 detector: one global threshold, known noise power."""
    power = np.abs(rd) ** 2 if np.iscomplexobj(rd) else np.asarray(rd, dtype=float)
    return power > noise_power_rd * np.log(1.0 / pfa)


def detections_to_peaks(rd: np.ndarray, detections: np.ndarray, noise_power_rd: float | None = None) -> list[RDPeak]:
    """Keep detected cells that are 3x3 local maxima (one peak per target mainlobe)."""
    power = np.abs(rd) ** 2
    local_max = ndimage.maximum_filter(power, size=3, mode=("wrap", "nearest"))
    idx = np.argwhere(detections & (power == local_max))
    ref = 1.0 if noise_power_rd is None else noise_power_rd
    peaks = [RDPeak(int(p), int(q), float(10 * np.log10(power[p, q] / ref))) for p, q in idx]
    return sorted(peaks, key=lambda pk: (pk.range_index, pk.doppler_index))
