"""Step 2: descriptive statistics, reliability, and assumption checks.

Produces:
  results/table3_descriptives.csv   n, M, SD, skew, kurtosis, % at max/min, alpha, omega
  results/table1_correlations.csv   correlations among the six subscales, CTA, GPA
  results/assumption_checks.txt     Mardia's tests, multivariate outliers, VIFs,
                                    univariate outliers (|z| >= 3.29)

Usage:
    python scripts/02_descriptives.py [--data data/ags.dat]
"""
import argparse

import numpy as np
import pandas as pd
from scipy import stats

import config as C
from utils import cronbach_alpha, load_data, mcdonald_omega


def describe(x, lo=None, hi=None):
    x = x.dropna()
    return {
        "n": len(x), "M": x.mean(), "SD": x.std(ddof=1),
        "Skew": stats.skew(x, bias=False), "Kurt": stats.kurtosis(x, bias=False),
        "pct_max": np.nan if hi is None else 100 * np.isclose(x, hi).mean(),
        "pct_min": np.nan if lo is None else 100 * np.isclose(x, lo).mean(),
    }


def mardia(X):
    """Mardia's multivariate skewness and kurtosis (ML covariance)."""
    n, p = X.shape
    c = X - X.mean(axis=0)
    D = c @ np.linalg.inv(c.T @ c / n) @ c.T
    b1 = (D ** 3).sum() / n ** 2
    b2 = (np.diag(D) ** 2).mean()
    df_skew = p * (p + 1) * (p + 2) / 6
    chi2_skew = n * b1 / 6
    z_kurt = (b2 - p * (p + 2)) / np.sqrt(8 * p * (p + 2) / n)
    return dict(b1=b1, chi2=chi2_skew, df=df_skew, p_skew=stats.chi2.sf(chi2_skew, df_skew),
                b2=b2, z=z_kurt, p_kurt=2 * stats.norm.sf(abs(z_kurt)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=str(C.DATA_FILE))
    a = ap.parse_args()
    df = load_data(a.data)
    out = C.results_dir(a.data)

    # ---- Table 3
    rows = []
    for s in C.SUBSCALES:
        r = describe(df[s], *C.AGQ_RANGE)
        items = df[C.SUBSCALE_ITEMS[s]]
        r.update(Variable=C.SUBSCALE_LABELS[s], alpha=cronbach_alpha(items), omega=mcdonald_omega(items))
        rows.append(r)
    r = describe(df.ctam, *C.CTA_RANGE)
    r.update(Variable="Cognitive test anxiety", alpha=cronbach_alpha(df[C.CTA_ITEMS]),
             omega=mcdonald_omega(df[C.CTA_ITEMS]))
    rows.append(r)
    r = describe(df.cgpa)
    r.update(Variable="Cumulative GPA", alpha=np.nan, omega=np.nan)
    rows.append(r)
    t3 = pd.DataFrame(rows)[["Variable", "n", "M", "SD", "Skew", "Kurt", "pct_max", "pct_min", "alpha", "omega"]]
    t3.round(3).to_csv(out / "table3_descriptives.csv", index=False)

    # ---- Table 1
    vars_ = C.SUBSCALES + ["ctam", "cgpa"]
    corr = df[vars_].corr()
    corr.round(3).to_csv(out / "table1_correlations.csv")

    # ---- Assumption checks
    X = df[C.SUBSCALES].dropna().values
    m = mardia(X)
    S = np.cov(X, rowvar=False)
    d2 = np.einsum("ij,jk,ik->i", X - X.mean(0), np.linalg.inv(S), X - X.mean(0))
    crit = stats.chi2.ppf(0.999, len(C.SUBSCALES))
    R = df[C.SUBSCALES].corr().values
    vif = np.diag(np.linalg.inv(R))
    z = (df[vars_] - df[vars_].mean()) / df[vars_].std()
    iu = np.triu_indices(6, 1)

    elev_r = {v: df[["elev", v]].dropna().corr().iloc[0, 1] for v in ("cgpa", "ctam")}
    lines = [
        f"N = {len(df)}; complete on six subscales = {len(X)}",
        f"Mardia skewness: b1 = {m['b1']:.2f}, chi2({m['df']:.0f}) = {m['chi2']:.2f}, p = {m['p_skew']:.3g}",
        f"Mardia kurtosis: b2 = {m['b2']:.2f}, z = {m['z']:.2f}, p = {m['p_kurt']:.3g}",
        f"Multivariate outliers (D2 > chi2(6, .001) = {crit:.2f}): {(d2 > crit).sum()} "
        f"({100 * (d2 > crit).mean():.1f}%); max D2 = {d2.max():.2f}",
        f"Subscale correlations: {R[iu].min():.2f} to {R[iu].max():.2f}",
        "VIF: " + ", ".join(f"{s} = {v:.2f}" for s, v in zip(C.SUBSCALES, vif)),
        "Univariate |z| >= 3.29: " + ", ".join(f"{v} = {int((z[v].abs() >= 3.29).sum())}" for v in vars_),
        f"GPA-CTA r = {corr.loc['cgpa', 'ctam']:.3f}",
        f"Overall goal endorsement (elev) with GPA r = {elev_r['cgpa']:.3f}; with CTA r = {elev_r['ctam']:.3f}",
    ]
    (out / "assumption_checks.txt").write_text("\n".join(lines) + "\n")
    print(t3.round(2).to_string(index=False))
    print("\n".join(lines))


if __name__ == "__main__":
    main()
