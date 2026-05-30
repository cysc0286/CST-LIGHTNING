"""Shared helpers for digital EMC analysis scripts."""

from __future__ import annotations


def crossing_duration(times: list[float], values: list[float], threshold: float, above: bool) -> float:
    """Return the total duration for which a waveform is above/below a threshold.

    Linear interpolation is used for intervals that cross the threshold between
    two sampled points. Equality is treated as not crossing, matching the
    previous script-local behavior.
    """
    if len(times) != len(values):
        raise ValueError("times and values must have the same length")
    total = 0.0
    for i in range(1, len(times)):
        t0, t1 = times[i - 1], times[i]
        v0, v1 = values[i - 1], values[i]
        ok0 = v0 > threshold if above else v0 < threshold
        ok1 = v1 > threshold if above else v1 < threshold
        if ok0 and ok1:
            total += t1 - t0
        elif ok0 != ok1 and v1 != v0:
            frac = (threshold - v0) / (v1 - v0)
            tc = t0 + max(0.0, min(1.0, frac)) * (t1 - t0)
            total += (tc - t0) if ok0 else (t1 - tc)
    return total
