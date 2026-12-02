"""Cleaning functions for TESS light curves."""
import numpy as np


def clean_lightcurve(lc, sigma_upper=4, exclude=None):
    """Remove NaNs and upward outliers; optionally drop time ranges.

    exclude: list of (start, end) BTJD ranges to drop, e.g. [(1347.25, 1349.5)].
    Only upward outliers are clipped, so transits (dips) are never removed.
    """
    lc = lc.remove_nans()
    lc = lc.remove_outliers(sigma_upper=sigma_upper, sigma_lower=np.inf)
    if exclude:
        t = lc.time.value
        bad = np.zeros(len(lc), dtype=bool)
        for start, end in exclude:
            bad |= (t > start) & (t < end)
        lc = lc[~bad]
    return lc


def flatten_masked(lc, period, t0, duration, window_length=401):
    """Flatten a light curve with its transits masked out of the trend fit.

    Returns the flattened light curve and the trend that was divided out.
    """
    mask = lc.create_transit_mask(period=period, transit_time=t0, duration=duration)
    flat, trend = lc.flatten(window_length=window_length, mask=mask, return_trend=True)
    return flat, trend