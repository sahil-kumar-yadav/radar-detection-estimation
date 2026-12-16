"""Radar detection: hypothesis testing, Neyman-Pearson threshold and CFAR."""

from .cfar import (
    CFARConfig,
    CFARResult,
    ca_cfar_alpha,
    ca_cfar_pd_swerling1,
    ca_threshold_map,
    calibrate_alpha,
    cfar_detect,
    design_alpha,
    detections_to_peaks,
    effective_training_cells,
    fixed_threshold_detect,
    noise_estimate_map,
    os_cfar_alpha,
    os_cfar_pfa,
    os_threshold_map,
)
from .hypothesis_testing import (
    energy_detector_pd,
    matched_filter_detector_pd,
    pd_model,
    pd_nonfluctuating,
    pd_swerling1,
    pfa_for_threshold,
    required_snr_db,
    roc_curve,
    threshold_for_pfa,
)

__all__ = [
    "CFARConfig", "CFARResult", "ca_cfar_alpha", "ca_cfar_pd_swerling1", "ca_threshold_map", "calibrate_alpha", "design_alpha", "noise_estimate_map", "cfar_detect",
    "detections_to_peaks", "effective_training_cells", "fixed_threshold_detect", "os_cfar_alpha", "os_cfar_pfa", "os_threshold_map",
    "energy_detector_pd", "matched_filter_detector_pd", "pd_model", "pd_nonfluctuating", "pd_swerling1",
    "pfa_for_threshold", "required_snr_db", "roc_curve", "threshold_for_pfa",
]
