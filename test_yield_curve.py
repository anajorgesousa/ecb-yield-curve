"""Tests for the functions in yield_curve.py. Run with: pytest"""

import numpy as np

from yield_curve import fit_nelson_siegel, fit_svensson, grid_starts, nelson_siegel, svensson

M = np.array([0.25, 0.5, 1, 2, 3, 5, 7, 10, 15, 20, 30])


def test_nelson_siegel_is_svensson_without_the_second_hump():
    assert np.allclose(nelson_siegel(M, 3, -1, 2, 1.5), svensson(M, 3, -1, 2, 0, 1.5, 4))


def test_svensson_fit_recovers_a_known_curve():
    y = svensson(M, 2.5, -1.0, 3.0, 4.0, 1.0, 10.0)
    fit = fit_svensson(M, y, grid_starts(M, y))
    assert np.abs(fit.fun).max() < 1e-6


def test_nelson_siegel_fit_recovers_a_known_curve():
    y = nelson_siegel(M, 3.0, -2.0, 1.0, 2.0)
    assert np.abs(fit_nelson_siegel(M, y).fun).max() < 1e-6


def test_more_starting_points_never_make_the_fit_worse():
    y = svensson(M, 2.5, -1.0, 3.0, 4.0, 1.0, 10.0)
    starts = grid_starts(M, y)
    assert fit_svensson(M, y, starts).cost <= fit_svensson(M, y, starts[:1]).cost
