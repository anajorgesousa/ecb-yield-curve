# Euro area yield curve (ECB)

The euro area yield curve for AAA-rated government bonds, using public data from the European Central Bank (ECB). The project downloads the curve, checks the Svensson formula that the ECB uses, estimates its six parameters again in every month from 2004 to 2026 and compares it with the simpler Nelson-Siegel model, in Python.

## Data

Daily series from the [ECB Data Portal](https://data.ecb.europa.eu) public API (no login needed), dataset `YC`, key `B.U2.EUR.4F.G_N_A.SV_C_YM`:

| Series | Codes |
|---|---|
| Spot rates at 11 maturities, from 3 months to 30 years | `SR_3M`, `SR_6M`, `SR_1Y`, `SR_2Y`, `SR_3Y`, `SR_5Y`, `SR_7Y`, `SR_10Y`, `SR_15Y`, `SR_20Y`, `SR_30Y` |
| Svensson parameters | `BETA0`, `BETA1`, `BETA2`, `BETA3`, `TAU1`, `TAU2` |

The daily data cover 6 September 2004 to 3 December 2026 (5,688 trading days, no missing values). The notebooks use the last trading day of each month, from September 2004 to November 2026 (267 months). The data were retrieved on 4 December 2026.

## Notebooks

1. `01_ecb_data.ipynb` – downloads the series with Python (requests and pandas), keeps the last trading day of each month, plots the curve on four dates and saves the data in `data/`.
2. `02_svensson.ipynb` – writes the Svensson formula, checks it against the published spot rates and fits the six parameters for November 2026 by least squares, first from a simple starting point and then from a grid of starting points, with charts of the fitted curve and of the error at each maturity.
3. `03_recalibration.ipynb` – fits the model in all 267 months, compares the fitted parameters with the ECB's and compares the fit with the Nelson-Siegel model.

The functions used in notebook 03 are in `yield_curve.py`, and `test_yield_curve.py` tests them with pytest.

## Main findings

- The 10-year rate was below the 3-month rate at every month end from March 2023 to December 2024 (22 months). This did not happen at any earlier month end since 2004.
- With the ECB's own parameters, the Svensson formula reproduces the published spot rates in all 267 months, with a largest difference of about 0.0000000001 percentage points.
- Starting from a simple guess, the fit for November 2026 stops at a local minimum: β2 and β3 are about 323 and −324 and the error is 2.2 basis points (RMSE). Starting from the best point on a grid of τ1 and τ2 values, with the betas found by linear least squares, recovers the ECB parameters.
- With one starting point the error stays above 0.1 basis points in 15 of the 267 months. With the ten best starting points the largest error in any month is 0.0001 basis points.
- In 26 months the fitted parameters differ from the ECB's by more than 0.01, but the two curves differ by at most 0.0002 basis points. The parameters are not unique, so month-to-month changes in a single parameter need care.
- The Nelson-Siegel model, with four parameters instead of six, misses the eleven rates by 4.1 basis points on average, with a maximum of 15.1 basis points in October 2008 and yearly averages between 4.7 and 5.7 basis points from 2023 to 2026.

## Limitations

The ECB estimates the curve from the yields of individual government bonds, which are not published with the curve. This project fits the published spot rates, which are themselves values of the ECB's Svensson curve. It therefore checks the formula and the fitting method, not the ECB's estimate, and the comparison with Nelson-Siegel shows how much the second hump changes the curve, not which model prices bonds better.

## How to run

Tested with Python 3.12.

```
git clone https://github.com/anajorgesousa/ecb-yield-curve.git
cd ecb-yield-curve
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Then run the notebooks in order (01 to 03), for example in VS Code with the Jupyter extension. Notebook 03 takes about a minute and a half.

To run the tests:

```
pytest
```

## Licence

MIT License (see `LICENSE`).
