"""Temperature sensitivity and surrogate modeling for simulated RbSnBr3 solar cells.

Steps
1. Temperature coefficients for Devices I-IV (270-360 K) and the optimized
   Device IV over 275-500 K.
2. Surrogate models of PCE vs. temperature, tested two ways: random split
   (interpolation) and a held-out hot range (extrapolation, T > 425 K).
3. One-at-a-time sensitivity of PCE to ten device parameters.

All inputs are SCAPS-1D simulation outputs, not measured devices.
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures

from load_data import DEVICES, load_device_temperature, load_sweeps

ROOT = Path(__file__).resolve().parent
FIG = ROOT
FIG.mkdir(parents=True, exist_ok=True)
SEED = 42


def temp_coefficients(df, label):
    """Linear fit of each metric against temperature."""
    out = {"set": label, "T_min_K": float(df.T_K.min()), "T_max_K": float(df.T_K.max())}
    for m in ["PCE_pct", "Voc_V", "FF_pct"]:
        slope = np.polyfit(df.T_K, df[m], 1)[0]
        out[f"d{m}_dT"] = float(slope)
    ref = np.interp(300, df.T_K, df.PCE_pct)
    out["PCE_at_300K"] = float(ref)
    out["relative_PCE_coeff_pct_per_K"] = float(100 * out["dPCE_pct_dT"] / ref)
    out["dVoc_dT_mV_per_K"] = float(1000 * out.pop("dVoc_V_dT"))
    return out


def models():
    return {
        "linear": LinearRegression(),
        "quadratic": make_pipeline(PolynomialFeatures(2), LinearRegression()),
        "random_forest": RandomForestRegressor(n_estimators=300, random_state=SEED),
    }


def score(model, Xtr, ytr, Xte, yte):
    model.fit(Xtr, ytr)
    pred = model.predict(Xte)
    return {"R2": float(r2_score(yte, pred)), "MAE_pct": float(mean_absolute_error(yte, pred))}, pred


def main():
    results = {}

    # 1. Temperature coefficients
    dev = load_device_temperature()
    sweeps = load_sweeps()
    temp4 = sweeps[sweeps.parameter == "temperature"].rename(columns={"value": "T_K"})
    coeffs = [temp_coefficients(g, f"Device {d} (270-360 K)") for d, g in dev.groupby("device")]
    coeffs.append(temp_coefficients(temp4, "Device IV (275-500 K)"))
    results["temperature_coefficients"] = coeffs

    fig, ax = plt.subplots(figsize=(6, 4))
    for d, g in dev.groupby("device"):
        ax.plot(g.T_K, g.PCE_pct, "o-", ms=3, label=f"Device {d}: {DEVICES[d]}")
    ax.set(xlabel="Temperature (K)", ylabel="Simulated PCE (%)",
           title="Simulated PCE vs. temperature, Devices I-IV")
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(FIG / "pce_vs_temperature_devices.png", dpi=150)
    plt.close(fig)

    # 2. Surrogate models: interpolation vs. extrapolation
    X = temp4[["T_K"]].to_numpy()
    y = temp4.PCE_pct.to_numpy()
    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.2, random_state=SEED)
    hot = X[:, 0] > 425
    results["surrogates"] = {"interpolation_random_80_20": {}, "extrapolation_T_above_425K": {}}
    preds = {}
    for name, m in models().items():
        results["surrogates"]["interpolation_random_80_20"][name], _ = score(m, Xtr, ytr, Xte, yte)
        s, p = score(models()[name], X[~hot], y[~hot], X[hot], y[hot])
        results["surrogates"]["extrapolation_T_above_425K"][name] = s
        preds[name] = p

    fig, ax = plt.subplots(figsize=(6, 4))
    ax.plot(X[:, 0], y, "k.", label="SCAPS-1D (Device IV)")
    for name, p in preds.items():
        ax.plot(X[hot, 0], p, label=f"{name} (trained on T <= 425 K)")
    ax.axvline(425, ls="--", c="grey")
    ax.set(xlabel="Temperature (K)", ylabel="PCE (%)",
           title="Extrapolating PCE to unseen hot conditions")
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(FIG / "extrapolation_test.png", dpi=150)
    plt.close(fig)

    # 3. One-at-a-time sensitivity of PCE
    span = (sweeps.groupby("parameter").PCE_pct.agg(lambda s: s.max() - s.min())
            .sort_values(ascending=False))
    results["one_at_a_time_PCE_span_pct"] = {k: float(v) for k, v in span.items()}

    fig, ax = plt.subplots(figsize=(6, 4))
    span.sort_values().plot.barh(ax=ax, color="#4C72B0")
    ax.set(xlabel="PCE range across sweep (percentage points)",
           title="One-at-a-time sensitivity, Device IV")
    fig.tight_layout()
    fig.savefig(FIG / "oat_sensitivity.png", dpi=150)
    plt.close(fig)

    with open(ROOT / "metrics.json", "w") as f:
        json.dump(results, f, indent=2)
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
"""Temperature sensitivity and surrogate modeling for simulated RbSnBr3 solar cells.

Steps
1. Temperature coefficients for Devices I-IV (270-360 K) and the optimized
   Device IV over 275-500 K.
2. Surrogate models of PCE vs. temperature, tested two ways: random split
   (interpolation) and a held-out hot range (extrapolation, T > 425 K).
3. One-at-a-time sensitivity of PCE to ten device parameters.

All inputs are SCAPS-1D simulation outputs, not measured devices.
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures

from load_data import DEVICES, load_device_temperature, load_sweeps

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "results" / "figures"
FIG.mkdir(parents=True, exist_ok=True)
SEED = 42


def temp_coefficients(df, label):
    """Linear fit of each metric against temperature."""
    out = {"set": label, "T_min_K": float(df.T_K.min()), "T_max_K": float(df.T_K.max())}
    for m in ["PCE_pct", "Voc_V", "FF_pct"]:
        slope = np.polyfit(df.T_K, df[m], 1)[0]
        out[f"d{m}_dT"] = float(slope)
    ref = np.interp(300, df.T_K, df.PCE_pct)
    out["PCE_at_300K"] = float(ref)
    out["relative_PCE_coeff_pct_per_K"] = float(100 * out["dPCE_pct_dT"] / ref)
    out["dVoc_dT_mV_per_K"] = float(1000 * out.pop("dVoc_V_dT"))
    return out


def models():
    return {
        "linear": LinearRegression(),
        "quadratic": make_pipeline(PolynomialFeatures(2), LinearRegression()),
        "random_forest": RandomForestRegressor(n_estimators=300, random_state=SEED),
    }


def score(model, Xtr, ytr, Xte, yte):
    model.fit(Xtr, ytr)
    pred = model.predict(Xte)
    return {"R2": float(r2_score(yte, pred)), "MAE_pct": float(mean_absolute_error(yte, pred))}, pred


def main():
    results = {}

    # 1. Temperature coefficients
    dev = load_device_temperature()
    sweeps = load_sweeps()
    temp4 = sweeps[sweeps.parameter == "temperature"].rename(columns={"value": "T_K"})
    coeffs = [temp_coefficients(g, f"Device {d} (270-360 K)") for d, g in dev.groupby("device")]
    coeffs.append(temp_coefficients(temp4, "Device IV (275-500 K)"))
    results["temperature_coefficients"] = coeffs

    fig, ax = plt.subplots(figsize=(6, 4))
    for d, g in dev.groupby("device"):
        ax.plot(g.T_K, g.PCE_pct, "o-", ms=3, label=f"Device {d}: {DEVICES[d]}")
    ax.set(xlabel="Temperature (K)", ylabel="Simulated PCE (%)",
           title="Simulated PCE vs. temperature, Devices I-IV")
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(FIG / "pce_vs_temperature_devices.png", dpi=150)
    plt.close(fig)

    # 2. Surrogate models: interpolation vs. extrapolation
    X = temp4[["T_K"]].to_numpy()
    y = temp4.PCE_pct.to_numpy()
    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.2, random_state=SEED)
    hot = X[:, 0] > 425
    results["surrogates"] = {"interpolation_random_80_20": {}, "extrapolation_T_above_425K": {}}
    preds = {}
    for name, m in models().items():
        results["surrogates"]["interpolation_random_80_20"][name], _ = score(m, Xtr, ytr, Xte, yte)
        s, p = score(models()[name], X[~hot], y[~hot], X[hot], y[hot])
        results["surrogates"]["extrapolation_T_above_425K"][name] = s
        preds[name] = p

    fig, ax = plt.subplots(figsize=(6, 4))
    ax.plot(X[:, 0], y, "k.", label="SCAPS-1D (Device IV)")
    for name, p in preds.items():
        ax.plot(X[hot, 0], p, label=f"{name} (trained on T <= 425 K)")
    ax.axvline(425, ls="--", c="grey")
    ax.set(xlabel="Temperature (K)", ylabel="PCE (%)",
           title="Extrapolating PCE to unseen hot conditions")
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(FIG / "extrapolation_test.png", dpi=150)
    plt.close(fig)

    # 3. One-at-a-time sensitivity of PCE
    span = (sweeps.groupby("parameter").PCE_pct.agg(lambda s: s.max() - s.min())
            .sort_values(ascending=False))
    results["one_at_a_time_PCE_span_pct"] = {k: float(v) for k, v in span.items()}

    fig, ax = plt.subplots(figsize=(6, 4))
    span.sort_values().plot.barh(ax=ax, color="#4C72B0")
    ax.set(xlabel="PCE range across sweep (percentage points)",
           title="One-at-a-time sensitivity, Device IV")
    fig.tight_layout()
    fig.savefig(FIG / "oat_sensitivity.png", dpi=150)
    plt.close(fig)

    with open(ROOT / "results" / "metrics.json", "w") as f:
        json.dump(results, f, indent=2)
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
