"""Svensson and Nelson-Siegel yield curve models, and functions to fit them to spot rates."""

import numpy as np
from scipy.optimize import least_squares

MATURITIES = {"SR_3M": 0.25, "SR_6M": 0.5, "SR_1Y": 1, "SR_2Y": 2, "SR_3Y": 3, "SR_5Y": 5,
              "SR_7Y": 7, "SR_10Y": 10, "SR_15Y": 15, "SR_20Y": 20, "SR_30Y": 30}
PARAMETERS = ["BETA0", "BETA1", "BETA2", "BETA3", "TAU1", "TAU2"]
TAUS = np.geomspace(0.1, 30, 30)


def loadings(m, tau1, tau2):
    """The four Svensson factors for each maturity m (in years)."""
    x1 = m / tau1
    x2 = m / tau2
    level = np.ones_like(m)
    slope = (1 - np.exp(-x1)) / x1
    curve1 = slope - np.exp(-x1)
    curve2 = (1 - np.exp(-x2)) / x2 - np.exp(-x2)
    return np.column_stack([level, slope, curve1, curve2])


def svensson(m, beta0, beta1, beta2, beta3, tau1, tau2):
    """Svensson spot rate (%) for each maturity m (in years)."""
    return loadings(m, tau1, tau2) @ np.array([beta0, beta1, beta2, beta3])


def nelson_siegel(m, beta0, beta1, beta2, tau1):
    """Nelson-Siegel spot rate (%): the Svensson model without the second hump."""
    return loadings(m, tau1, tau1)[:, :3] @ np.array([beta0, beta1, beta2])


def rmse_bp(fit):
    """Root mean squared error of a fit, in basis points."""
    return np.sqrt(np.mean(fit.fun ** 2)) * 100


def grid_starts(m, y, n=10):
    """The n best pairs of tau values on the grid, with the betas found by linear least squares."""
    candidates = []
    for tau1 in TAUS:
        for tau2 in TAUS:
            if tau1 == tau2:
                continue
            X = loadings(m, tau1, tau2)
            betas = np.linalg.lstsq(X, y, rcond=None)[0]
            sse = np.sum((X @ betas - y) ** 2)
            candidates.append((sse, [*betas, tau1, tau2]))
    candidates.sort(key=lambda candidate: candidate[0])
    return [start for sse, start in candidates[:n]]


def fit_svensson(m, y, starts):
    """Fit the Svensson model from each starting point and keep the best fit."""
    bounds = ([-np.inf] * 4 + [0.05, 0.05], [np.inf] * 4 + [30, 30])
    fits = [least_squares(lambda p: svensson(m, *p) - y, start, bounds=bounds) for start in starts]
    return min(fits, key=lambda fit: fit.cost)


def fit_nelson_siegel(m, y):
    """Fit the Nelson-Siegel model, starting from the best tau value on the grid."""
    best_sse = np.inf
    for tau1 in TAUS:
        X = loadings(m, tau1, tau1)[:, :3]
        betas = np.linalg.lstsq(X, y, rcond=None)[0]
        sse = np.sum((X @ betas - y) ** 2)
        if sse < best_sse:
            best_sse, start = sse, [*betas, tau1]
    bounds = ([-np.inf] * 3 + [0.05], [np.inf] * 3 + [30])
    return least_squares(lambda p: nelson_siegel(m, *p) - y, start, bounds=bounds)
