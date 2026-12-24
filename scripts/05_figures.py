"""Step 5: draw the paper's summary figures from the results/ tables.

These figures use only aggregate results (no raw data), so they can be
rebuilt by anyone who clones the repository.

  figures/fig_lpa_profiles.png    profile means on the raw 1-7 scale
  figures/fig_bch_outcomes.png    BCH means of GPA and test anxiety by profile (+/- 1 SE)
  figures/fig_model_bic.png       BIC for categorical, dimensional, and hybrid models

Usage:
    python scripts/05_figures.py
"""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.lines import Line2D

import config as C

plt.rcParams.update({"font.family": "DejaVu Serif", "font.size": 11,
                     "axes.spines.top": False, "axes.spines.right": False})
MARK = {"Low All-Around": ("o", "black"),
        "Moderate Intrapersonal Low Other-Based": ("s", "0.55"),
        "High All-Around": ("^", "0.2")}
SHORT = {"Low All-Around": "Low All-Around",
         "Moderate Intrapersonal Low Other-Based": "Moderate Intrapersonal,\nLow Other-Based",
         "High All-Around": "High All-Around"}


def profiles():
    df = pd.read_csv(C.RESULTS_DIR / "lpa3_profile_means.csv")
    fig, ax = plt.subplots(figsize=(7.5, 4.2), dpi=200)
    x = range(len(C.SUBSCALES))
    ax.axvspan(3.5, 5.5, color="0.92", zorder=0)
    for _, r in df.iterrows():
        m, c = MARK[r.profile]
        ax.plot(x, r[C.SUBSCALES], marker=m, color=c, lw=1.6, ms=7,
                label=f"{SHORT[r.profile].replace(chr(10), ' ')} (n = {r.n})")
    ax.set_xticks(list(x))
    ax.set_xticklabels([C.SUBSCALE_LABELS[s].replace("-", "-\n") for s in C.SUBSCALES])
    ax.set_ylim(1, 7)
    ax.set_ylabel("Mean endorsement (1-7)")
    ax.legend(frameon=False, fontsize=9, loc="lower left")
    ax.text(4.5, 6.8, "Other-based", ha="center", fontsize=9, color="0.35")
    fig.tight_layout()
    fig.savefig(C.FIGURES_DIR / "fig_lpa_profiles.png")


def bch():
    df = pd.read_csv(C.RESULTS_DIR / "lpa3_bch_outcomes.csv")
    df = df[df["sample"] == "full_N248"]
    fig, axes = plt.subplots(1, 2, figsize=(8, 3.8), dpi=200)
    for ax, (out, lab) in zip(axes, [("GPA", "Cumulative GPA"), ("CTA", "Cognitive test anxiety")]):
        d = df[df.outcome == out].reset_index(drop=True)
        for j, r in d.iterrows():
            m, c = MARK[r.profile]
            ax.errorbar(j, r["mean"], yerr=r.se, marker=m, color=c, ms=9, capsize=4, lw=1.4)
        ax.set_xticks(range(3))
        ax.set_xticklabels(["Low\nAll-Around", "Moderate Intra.,\nLow Other", "High\nAll-Around"], fontsize=9)
        ax.set_xlim(-0.5, 2.5)
        pad = 0.15
        ax.set_ylim(d["mean"].min() - d.se.max() - pad, d["mean"].max() + d.se.max() + pad)
        ax.set_ylabel(lab)
        ax.set_title(f"\u03c7\u00b2(2) = {d.overall_chi2[0]:.2f}, p = {d.overall_p[0]:.3f}", fontsize=10)
    fig.tight_layout()
    fig.savefig(C.FIGURES_DIR / "fig_bch_outcomes.png")


def bic():
    df = pd.read_csv(C.RESULTS_DIR / "fmm_model_comparison.csv")
    keep = ["3 profiles (retained)", "4 profiles", "6 profiles", "1 class x 1 factor",
            "1 class x 2 factors", "2 classes x 2 factors", "3 classes x 2 factors"]
    df = df.set_index("model").loc[keep].reset_index()
    style = {"Categorical": dict(marker="o", mfc="white", mec="black", ms=9, mew=1.5),
             "Dimensional": dict(marker="s", mfc="black", mec="black", ms=9),
             "Hybrid": dict(marker="D", mfc="0.5", mec="black", ms=9, mew=1.3)}
    fig, ax = plt.subplots(figsize=(7, 4.2), dpi=200)
    n = len(df)
    for i, r in df.iterrows():
        y = n - 1 - i
        ax.hlines(y, 4300, r.BIC, color="0.75", lw=1, zorder=1)
        ax.plot(r.BIC, y, ls="none", zorder=3, **style[r.type])
        ax.annotate(f"{r.BIC:.1f}", (r.BIC, y), xytext=(9, 0), textcoords="offset points",
                    va="center", fontsize=9)
    ax.set_yticks(range(n))
    ax.set_yticklabels(df.model.str.replace(" x ", " \u00d7 ")[::-1])
    ax.set_xlim(4300, 4900)
    ax.set_xlabel("BIC (lower = better)")
    handles = [Line2D([], [], ls="none", label=f"{t} {'(LPA)' if t == 'Categorical' else '(factor mixture)' if t == 'Hybrid' else ''}".strip(), **s)
               for t, s in style.items()]
    ax.legend(handles=handles, loc="lower right", frameon=False, fontsize=9)
    fig.tight_layout()
    fig.savefig(C.FIGURES_DIR / "fig_model_bic.png")


def main():
    C.FIGURES_DIR.mkdir(exist_ok=True)
    profiles()
    bch()
    bic()
    print(f"Saved figures to {C.FIGURES_DIR}")


if __name__ == "__main__":
    main()
