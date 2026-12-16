"""Plotting helpers for radar signals, range-Doppler maps and detections."""

from .channel_plots import (
    plot_data_matrix,
    plot_loss_vs_range,
    plot_noise_statistics,
    plot_received_pulse,
    plot_slow_time_phase,
)
from .detection_plots import (
    plot_cfar_loss,
    plot_detector_comparison,
    plot_masking,
    plot_nonhomogeneous,
    plot_pd_vs_snr,
    plot_roc,
)
from .doppler_plots import (
    plot_doppler_resolution,
    plot_doppler_windows,
    plot_gain_cascade,
    plot_range_doppler_map,
    plot_scalloping,
    plot_velocity_ambiguity,
    plot_window_comparison,
)
from .receiver_plots import (
    plot_mainlobe,
    plot_noise_after_mf,
    plot_pulse_compression,
    plot_resolution,
    plot_windows,
)
from .signal_plots import (
    plot_autocorrelation,
    plot_chirp_time_domain,
    plot_instantaneous_frequency,
    plot_pulse_train,
    plot_spectrogram,
    plot_spectrum,
)

__all__ = [
    "plot_cfar_loss",
    "plot_detector_comparison",
    "plot_masking",
    "plot_nonhomogeneous",
    "plot_pd_vs_snr",
    "plot_roc",
    "plot_doppler_resolution",
    "plot_doppler_windows",
    "plot_gain_cascade",
    "plot_range_doppler_map",
    "plot_scalloping",
    "plot_velocity_ambiguity",
    "plot_window_comparison",
    "plot_autocorrelation",
    "plot_chirp_time_domain",
    "plot_data_matrix",
    "plot_instantaneous_frequency",
    "plot_loss_vs_range",
    "plot_mainlobe",
    "plot_noise_after_mf",
    "plot_noise_statistics",
    "plot_pulse_compression",
    "plot_pulse_train",
    "plot_received_pulse",
    "plot_resolution",
    "plot_slow_time_phase",
    "plot_windows",
    "plot_spectrogram",
    "plot_spectrum",
]
