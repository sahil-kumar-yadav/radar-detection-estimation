"""Radar receiver: matched filtering, pulse compression and range processing."""

from .matched_filter import (
    matched_filter,
    matched_filter_taps,
    mismatch_loss_db,
    output_noise_gain,
    output_snr_gain,
    peak_response,
    pulse_compress,
)
from .range_processing import (
    RangeEstimate,
    estimate_ranges,
    interpolate_fft,
    power_threshold,
    range_axis,
    refine_peak_fft,
    refine_peak_parabolic,
)

__all__ = [
    "RangeEstimate",
    "estimate_ranges",
    "interpolate_fft",
    "matched_filter",
    "matched_filter_taps",
    "mismatch_loss_db",
    "output_noise_gain",
    "output_snr_gain",
    "peak_response",
    "power_threshold",
    "pulse_compress",
    "range_axis",
    "refine_peak_fft",
    "refine_peak_parabolic",
]
