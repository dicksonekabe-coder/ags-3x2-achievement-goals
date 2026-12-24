"""Step 1: screen for careless responding.

Four indicators are computed across the 43 survey items (18 AGQ + 25 CTA):

  1. Longstring   - the same answer on every AGQ item or every CTA item
  2. Even-odd     - within-person agreement between odd- and even-numbered
                    halves of each scale (Spearman-Brown corrected)
  3. Synonyms     - within-person correlation across item pairs that are
                    strongly correlated in the full sample (r > .60)
  4. Mahalanobis  - D-squared across all 43 items, p < .001

A case is flagged as a likely careless responder when it trips two or more
indicators. The primary analyses keep all cases; the flagged IDs feed the
sensitivity analysis (mplus/05_sensitivity).

Usage:
    python scripts/01_careless_responding.py [--data data/ags.dat]
"""
import argparse
from itertools import combinations

import numpy as np
import pandas as pd
from scipy import stats

import config as C
from utils import load_data


def longstring(df):
    """Longest run of identical consecutive answers within each scale."""
    def run(row):
        vals = row.dropna().values
        if len(vals) == 0:
            return 0
        best = cur = 1
        for a, b in zip(vals[:-1], vals[1:]):
            cur = cur + 1 if a == b else 1
            best = max(best, cur)
        return best
    return df[C.AGQ_ITEMS].apply(run, axis=1), df[C.CTA_ITEMS].apply(run, axis=1)


def even_odd(df):
    """Spearman-Brown corrected correlation of odd vs. even half-scale means.

    Halves come from the six AGQ subscales and the three CTA content factors,
    so each person has nine pairs of half-scores.
    """
    scales = [cols for cols in C.SUBSCALE_ITEMS.values()]
    scales += [[f"ca{i}" for i in items] for items in C.CTA_FACTORS.values()]
    odd = np.column_stack([df[s[0::2]].mean(axis=1) for s in scales])
    even = np.column_stack([df[s[1::2]].mean(axis=1) for s in scales])
    r = np.full(len(df), np.nan)
    for i in range(len(df)):
        o, e = odd[i], even[i]
        ok = ~np.isnan(o) & ~np.isnan(e)
        if ok.sum() > 2 and o[ok].std() > 0 and e[ok].std() > 0:
            r[i] = np.corrcoef(o[ok], e[ok])[0, 1]
    return 2 * r / (1 + r)          # can fall below -1 for very inconsistent cases


def synonyms(df):
    """Within-person correlation across 'synonym' item pairs."""
    items = C.AGQ_ITEMS + C.CTA_ITEMS
    R = df[items].corr()
    pairs = [(a, b) for a, b in combinations(items, 2) if R.loc[a, b] > C.SYNONYM_PAIR_R]
    x = np.column_stack([df[a] for a, _ in pairs])
    y = np.column_stack([df[b] for _, b in pairs])
    r = np.full(len(df), np.nan)
    for i in range(len(df)):
        ok = ~np.isnan(x[i]) & ~np.isnan(y[i])
        if ok.sum() > 2 and x[i, ok].std() > 0 and y[i, ok].std() > 0:
            r[i] = np.corrcoef(x[i, ok], y[i, ok])[0, 1]
    return r, len(pairs)


def mahalanobis(df):
    """D-squared across all 43 items (item means replace the few missing values)."""
    items = C.AGQ_ITEMS + C.CTA_ITEMS
    x = df[items].fillna(df[items].mean()).values
    diff = x - x.mean(axis=0)
    d2 = np.einsum("ij,jk,ik->i", diff, np.linalg.pinv(np.cov(x, rowvar=False)), diff)
    return d2, stats.chi2.sf(d2, df=len(items))


def apply_rules(ind):
    """Turn indicator values into 0/1 flags (missing indicator = not flagged)."""
    flags = pd.DataFrame(index=ind.index)
    flags["LS"] = ((ind.ls_agq >= C.LONGSTRING_AGQ_MAX) | (ind.ls_cta >= C.LONGSTRING_CTA_MAX)).astype(int)
    flags["EO"] = (ind.eo < C.EVEN_ODD_CUTOFF).astype(int)
    flags["PS"] = (ind.syn < C.SYNONYM_CUTOFF).astype(int)
    flags["MD"] = (ind.pD < C.MAHALANOBIS_P).astype(int)
    flags["n_flags"] = flags.sum(axis=1)
    return flags


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=str(C.DATA_FILE))
    a = ap.parse_args()
    out_file = C.results_dir(a.data) / "careless_responding_flags.csv"

    df = load_data(a.data)
    ind = pd.DataFrame({"id": df.id})
    ind["ls_agq"], ind["ls_cta"] = longstring(df)
    ind["eo"] = even_odd(df)
    ind["syn"], n_pairs = synonyms(df)
    ind["D2"], ind["pD"] = mahalanobis(df)
    out = pd.concat([ind, apply_rules(ind)], axis=1)
    out.to_csv(out_file, index=False)

    flagged = out.loc[out.n_flags >= C.MIN_FLAGS, "id"].astype(int).tolist()
    print(f"Synonym pairs (r > {C.SYNONYM_PAIR_R}): {n_pairs}")
    print("Cases flagged by each indicator:")
    print(out[["LS", "EO", "PS", "MD"]].sum().to_string())
    print(f"Flagged on {C.MIN_FLAGS}+ indicators: {len(flagged)} -> IDs {flagged}")
    print(f"Saved {out_file}")


if __name__ == "__main__":
    main()
