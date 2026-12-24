"""Step 3: how much do the LPA profiles differ in level vs. shape?

Takes the profile means from the Mplus LPA output and splits the
between-profile sum of squares into
  - elevation: each profile's average across the six goals, and
  - shape: each goal's deviation from that profile average
(Cronbach & Gleser, 1953). Profiles are unweighted and centered on the mean
of the profile means for each goal, on the raw 1-7 metric.

The profile means below are from the 3-profile solution (N = 248). Replace
them with your own Mplus output if you rerun the LPA.

Usage:
    python scripts/03_elevation_shape.py
"""
import numpy as np
import pandas as pd

import config as C

# Profile means on the raw 1-7 metric (Mplus MODEL RESULTS, 3 classes)
PROFILE_MEANS = pd.DataFrame(
    [[3.53, 3.75, 3.56, 3.62, 3.35, 3.69],    # Low All-Around (n = 60)
     [5.38, 5.55, 5.29, 5.40, 3.22, 3.96],    # Moderate Intrapersonal, Low Other-Based (n = 95)
     [6.60, 6.68, 6.51, 6.67, 5.01, 5.79]],   # High All-Around (n = 93)
    index=["Low All-Around", "Moderate Intrapersonal", "High All-Around"],
    columns=C.SUBSCALES,
)


def decompose(means: pd.DataFrame):
    m = means.values
    centered = m - m.mean(axis=0)
    elev = centered.mean(axis=1, keepdims=True)
    total = (centered ** 2).sum()
    ss_elev = (m.shape[1] * elev ** 2).sum()
    ss_shape = ((centered - elev) ** 2).sum()
    return ss_elev / total, ss_shape / total


def main():
    e, s = decompose(PROFILE_MEANS)
    r23 = np.corrcoef(PROFILE_MEANS.iloc[1], PROFILE_MEANS.iloc[2])[0, 1]
    text = (f"Elevation share of between-profile SS: {100 * e:.1f}%\n"
            f"Shape share of between-profile SS:     {100 * s:.1f}%\n"
            f"Correlation of Profile 2 and Profile 3 mean vectors: r = {r23:.2f}\n")
    C.RESULTS_DIR.mkdir(exist_ok=True)
    (C.RESULTS_DIR / "elevation_shape.txt").write_text(text)
    print(text)


if __name__ == "__main__":
    main()
