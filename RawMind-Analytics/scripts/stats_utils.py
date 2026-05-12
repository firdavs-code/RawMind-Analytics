"""
stats_utils.py
--------------
Reusable statistical functions built on NumPy.
Nothing that Pandas can't do, but sometimes you want
the raw NumPy version — faster, more explicit.
"""

import numpy as np
from typing import Union


ArrayLike = Union[list, np.ndarray]


def summary(arr: ArrayLike) -> dict:
    """Return key descriptive stats for a 1D array."""
    a = np.asarray(arr, dtype=float)
    a = a[~np.isnan(a)]  # drop NaNs

    return {
        "n": len(a),
        "mean": np.mean(a),
        "median": np.median(a),
        "std": np.std(a, ddof=1),
        "var": np.var(a, ddof=1),
        "min": np.min(a),
        "max": np.max(a),
        "range": np.ptp(a),
        "q1": np.percentile(a, 25),
        "q3": np.percentile(a, 75),
        "iqr": np.percentile(a, 75) - np.percentile(a, 25),
        "skew": _skew(a),
    }


def _skew(a: np.ndarray) -> float:
    """Pearson's moment coefficient of skewness."""
    n = len(a)
    if n < 3:
        return float("nan")
    mean = np.mean(a)
    std = np.std(a, ddof=1)
    if std == 0:
        return 0.0
    return (n / ((n - 1) * (n - 2))) * np.sum(((a - mean) / std) ** 3)


def z_scores(arr: ArrayLike) -> np.ndarray:
    """Standardize array to Z-scores."""
    a = np.asarray(arr, dtype=float)
    std = np.std(a, ddof=1)
    if std == 0:
        return np.zeros_like(a)
    return (a - np.mean(a)) / std


def detect_outliers_iqr(arr: ArrayLike, factor: float = 1.5) -> np.ndarray:
    """
    Return boolean mask of outliers using the IQR method.
    True = outlier.
    """
    a = np.asarray(arr, dtype=float)
    q1, q3 = np.percentile(a, [25, 75])
    iqr = q3 - q1
    lower = q1 - factor * iqr
    upper = q3 + factor * iqr
    return (a < lower) | (a > upper)


def moving_average(arr: ArrayLike, window: int = 7) -> np.ndarray:
    """Simple moving average using convolution."""
    a = np.asarray(arr, dtype=float)
    kernel = np.ones(window) / window
    return np.convolve(a, kernel, mode="valid")


def normalize(arr: ArrayLike) -> np.ndarray:
    """Min-max normalization to [0, 1] range."""
    a = np.asarray(arr, dtype=float)
    a_min, a_max = np.min(a), np.max(a)
    if a_max == a_min:
        return np.zeros_like(a)
    return (a - a_min) / (a_max - a_min)


def correlation_matrix(data: np.ndarray) -> np.ndarray:
    """Compute Pearson correlation matrix for a 2D array (rows=observations)."""
    return np.corrcoef(data, rowvar=False)


if __name__ == "__main__":
    sample = [12, 15, 14, 10, 18, 100, 13, 11, 9, 16]
    stats = summary(sample)
    for k, v in stats.items():
        print(f"  {k:<8}: {v:.4f}" if isinstance(v, float) else f"  {k:<8}: {v}")

    outliers = detect_outliers_iqr(sample)
    print(f"\nOutlier positions: {np.where(outliers)[0].tolist()}")
