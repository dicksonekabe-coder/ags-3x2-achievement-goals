"""Make a FAKE data set with the same layout as ags.dat.

The real data cannot be shared (see data/README.md). This script builds a
synthetic file with the same 58 columns so anyone can run the pipeline end
to end. The numbers mean nothing; they only mimic the structure:
two correlated goal dimensions (intrapersonal, other-based), ceiling effects
on the intrapersonal items, a 25-item 1-4 anxiety scale, self-reported GPA,
and a handful of careless responders.

Usage:
    python scripts/00_make_synthetic_data.py            # writes data/synthetic_ags.dat
"""
import argparse

import numpy as np
import pandas as pd

from config import AGQ_ITEMS, COLUMNS, CTA_ITEMS, DATA_DIR, MISSING, SUBSCALE_ITEMS


def simulate(n=248, n_careless=9, seed=2027):
    rng = np.random.default_rng(seed)
    # Two correlated latent dimensions
    cov = [[1.0, 0.45], [0.45, 1.0]]
    intra, other = rng.multivariate_normal([0, 0], cov, size=n).T

    items = {}
    for scale, cols in SUBSCALE_ITEMS.items():
        latent = intra if scale[0] in "ts" else other
        center = 5.5 if scale[0] in "ts" else 4.2     # intrapersonal items sit near the ceiling
        for c in cols:
            raw = center + 1.3 * latent + rng.normal(0, 0.6, n)
            items[c] = np.clip(np.rint(raw), 1, 7)

    elev = (intra + other) / 2
    anx_latent = 0.3 * elev + rng.normal(0, 0.95, n)
    for c in CTA_ITEMS:
        raw = 2.4 + 0.7 * anx_latent + rng.normal(0, 0.5, n)
        items[c] = np.clip(np.rint(raw), 1, 4)

    df = pd.DataFrame(items)

    # Careless responders: straight-lining or random answers
    idx = rng.choice(n, size=n_careless, replace=False)
    for k, i in enumerate(idx):
        if k < 3:      # straight-liners: same answer everywhere
            df.loc[i, AGQ_ITEMS] = rng.integers(1, 8)
            df.loc[i, CTA_ITEMS] = rng.integers(1, 5)
        else:          # random responders: answers jump between the scale ends
            df.loc[i, AGQ_ITEMS] = rng.choice([1, 7], len(AGQ_ITEMS))
            df.loc[i, CTA_ITEMS] = rng.choice([1, 4], len(CTA_ITEMS))

    # A little item-level missingness
    for _ in range(12):
        df.iloc[rng.integers(n), rng.integers(df.shape[1])] = np.nan

    out = pd.DataFrame({
        "cgpa": np.clip(np.round(3.4 + 0.15 * elev + rng.normal(0, 0.45, n), 2), 1.5, 4.0),
        "ctam": df[CTA_ITEMS].mean(axis=1),
        "plat": np.where(np.arange(n) < 186, 1, 2),
        "id": np.arange(1, n + 1),
    })
    out = pd.concat([out, df[AGQ_ITEMS + CTA_ITEMS]], axis=1)
    for s, cols in SUBSCALE_ITEMS.items():
        out[s] = df[cols].mean(axis=1)
    out["map"] = (out.tap + out.sap) / 2
    out["mav"] = (out.tav + out.sav) / 2
    out["pap"] = out.oap
    out["pav"] = out.oav
    out["elev"] = out[list(SUBSCALE_ITEMS)].mean(axis=1)
    out.loc[rng.choice(n, 5, replace=False), "cgpa"] = np.nan   # missing GPA
    return out[COLUMNS]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(DATA_DIR / "synthetic_ags.dat"))
    ap.add_argument("--n", type=int, default=248)
    ap.add_argument("--seed", type=int, default=2027)
    a = ap.parse_args()
    df = simulate(a.n, seed=a.seed)
    df.fillna(MISSING).to_csv(a.out, sep="\t", header=False, index=False,
                              float_format="%.5g")
    print(f"Wrote {len(df)} synthetic cases to {a.out}")


if __name__ == "__main__":
    main()
