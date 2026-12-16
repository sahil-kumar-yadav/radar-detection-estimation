"""Binary hypothesis testing for radar detection (Milestone 5).

Model of one range-Doppler cell after all coherent processing (M3, M4)::

    H0:  z = n                       n ~ CN(0, sigma^2)
    H1:  z = A e^{j phi} + n         A known amplitude, phase unknown (or random)

The test statistic is the power |z|^2 (square-law detector). Under H0 it is
exponential with mean sigma^2; under H1 it is non-central chi-square with 2
degrees of freedom. ``snr`` below is always the linear power ratio A^2 / sigma^2
measured in that cell.
"""

from __future__ import annotations

import numpy as np
from scipy import optimize, stats


# ----------------------------------------------------------------------------
# Threshold and false alarm (Neyman-Pearson, exact for H0)
# ----------------------------------------------------------------------------
def pfa_for_threshold(threshold: float, noise_power: float) -> float:
    """P(|z|^2 > threshold | H0) = exp(-threshold / sigma^2)."""
    return float(np.exp(-threshold / noise_power))


def threshold_for_pfa(pfa: float, noise_power: float) -> float:
    """Neyman-Pearson threshold on |z|^2: gamma = sigma^2 ln(1/Pfa)."""
    _check_pfa(pfa)
    return float(noise_power * np.log(1.0 / pfa))


def _check_pfa(pfa) -> None:
    if not np.all((np.asarray(pfa) > 0) & (np.asarray(pfa) < 1)):
        raise ValueError("pfa must be in (0, 1)")


# ----------------------------------------------------------------------------
# Detection probability for the two classical target models
# ----------------------------------------------------------------------------
def pd_nonfluctuating(snr, pfa):
    """Pd for a constant-amplitude target (Swerling 0), unknown phase.

    |z|^2 / (sigma^2 / 2) is non-central chi-square (2 dof, non-centrality 2 snr), so
    Pd = Q_1( sqrt(2 snr), sqrt(2 ln(1/Pfa)) ), the Marcum Q function.
    """
    _check_pfa(pfa)
    snr = np.asarray(snr, dtype=float)
    return stats.ncx2.sf(-2.0 * np.log(pfa), 2, 2.0 * snr)


def pd_swerling1(snr, pfa):
    """Pd for a Rayleigh-fluctuating target (Swerling 1): Pd = Pfa^(1 / (1 + snr))."""
    _check_pfa(pfa)
    return np.asarray(pfa, dtype=float) ** (1.0 / (1.0 + np.asarray(snr, dtype=float)))


_MODELS = {"swerling0": pd_nonfluctuating, "swerling1": pd_swerling1}


def pd_model(model: str):
    try:
        return _MODELS[model]
    except KeyError:
        raise ValueError(f"model must be one of {sorted(_MODELS)}") from None


def required_snr_db(pd: float, pfa: float, model: str = "swerling0") -> float:
    """SNR [dB] needed for the given Pd and Pfa."""
    if not 0.0 < pd < 1.0:
        raise ValueError("pd must be in (0, 1)")
    f = pd_model(model)
    sol = optimize.brentq(lambda s_db: float(f(10 ** (s_db / 10), pfa)) - pd, -20.0, 60.0, xtol=1e-10)
    return float(sol)


def roc_curve(snr_db: float, model: str = "swerling0", n: int = 400, pfa_min: float = 1e-10):
    """(Pfa, Pd) arrays for one SNR, with Pfa log-spaced between ``pfa_min`` and 0.999."""
    pfa = np.logspace(np.log10(pfa_min), np.log10(0.999), n)
    return pfa, pd_model(model)(10 ** (snr_db / 10), pfa)


# ----------------------------------------------------------------------------
# Energy (non-coherent) detector against the matched filter
# ----------------------------------------------------------------------------
def energy_detector_pd(snr_per_sample, n_samples: int, pfa: float):
    """Pd of the energy detector T = sum |x_i|^2 over ``n_samples`` samples.

    ``snr_per_sample`` is the linear input SNR per sample. With the statistic scaled
    by 2/sigma^2, T ~ chi2(2N) under H0 and ncx2(2N, 2N snr) under H1.
    """
    _check_pfa(pfa)
    thr = stats.chi2.isf(pfa, 2 * n_samples)
    return stats.ncx2.sf(thr, 2 * n_samples, 2.0 * n_samples * np.asarray(snr_per_sample, dtype=float))


def matched_filter_detector_pd(snr_per_sample, n_samples: int, pfa: float):
    """Pd of the matched-filter (coherent) detector: output SNR is N times the input SNR."""
    return pd_nonfluctuating(n_samples * np.asarray(snr_per_sample, dtype=float), pfa)
