# Achieving More, Worrying More: 3 × 2 Achievement Goals, GPA, and Cognitive Test Anxiety

Analysis code for a study of U.S. undergraduates (N = 248) that asks two questions:

1. How do students' **3 × 2 achievement goals** relate to both **cumulative GPA** and **cognitive test anxiety**?
2. Are achievement-goal "profiles" really **distinct types of students**, or are they better described as **positions along continuous dimensions**, or a **mix of both**?

**Author:** Dickson E. Ekabe, Ball State University (with Jerrell C. Cassady)
**Status:** manuscript in preparation; accepted for AERA 2027 (virtual i-Presentation).

> The participant data are **not** included in this repository (IRB restrictions). A synthetic
> data generator lets you run every Python step end to end. See [data/README.md](data/README.md).

---

## The analysis at a glance

```mermaid
flowchart LR
    A[ags.dat<br/>248 students<br/>18 AGQ + 25 CTAS-2 items + GPA] --> B[01 Careless<br/>responding screen]
    A --> C[02 Descriptives,<br/>reliability, assumptions]
    B -->|9 flagged IDs| S[05 Sensitivity<br/>analyses]
    A --> M[04 Mplus models]
    M --> M1[CFA: 3 × 2 AGQ<br/>and CTAS-2]
    M --> M2[LPA 1-6 profiles<br/>+ BCH outcomes]
    M --> M3[Factor mixture:<br/>dimensional vs. hybrid]
    M --> M4[SEM: six goals →<br/>GPA, test anxiety]
    M2 --> E[03 Elevation vs.<br/>shape split]
    M2 & M3 & M4 & S --> R[results/ tables] --> F[05 Figures]
```

## Main findings

| Question | Answer |
|---|---|
| Measurement | The six-factor 3 × 2 model fit best; separating intrapersonal from other-based goals mattered more than approach vs. avoidance. |
| Profiles | Three LPA profiles (Low All-Around, Moderate Intrapersonal / Low Other-Based, High All-Around) differed mainly in **level** (90.8% elevation vs. 9.2% shape). |
| Outcomes | The High All-Around profile had the **highest GPA and the highest test anxiety**, although GPA and anxiety were unrelated overall (r = .07). |
| Types or continuum? | Every model with continuous factors beat every profile-only model. **Hybrid** models (two continuous dimensions + a few classes) had the lowest BIC, but only one class (high intrapersonal, low other-based) replicated without the careless responders. |
| Robustness | Excluding the nine cases flagged for careless responding left the LPA, outcome differences, two-factor model, and SEM conclusions unchanged. |

![BIC comparison](figures/fig_model_bic.png)

## Repository layout

```
├── data/                     # NOT tracked: put ags.dat here (see data/README.md)
├── scripts/
│   ├── config.py             # paths, column names, item-to-scale map, screening cutoffs
│   ├── utils.py              # data loading, alpha, omega
│   ├── 00_make_synthetic_data.py
│   ├── 01_careless_responding.py
│   ├── 02_descriptives.py
│   ├── 03_elevation_shape.py
│   ├── 04_make_mplus_inputs.py
│   └── 05_figures.py
├── mplus/                    # generated .inp files (see mplus/README.md)
│   ├── 01_cfa/  02_lpa/  03_fmm/  04_sem/  05_sensitivity/
├── results/                  # aggregate results only (no individual-level data)
├── figures/
└── tests/
```

## How to run

```bash
pip install -r requirements.txt

# Try it with fake data first
python scripts/00_make_synthetic_data.py
python scripts/01_careless_responding.py --data data/synthetic_ags.dat
python scripts/02_descriptives.py      --data data/synthetic_ags.dat

# With the real file at data/ags.dat
python scripts/01_careless_responding.py
python scripts/02_descriptives.py
python scripts/03_elevation_shape.py
python scripts/04_make_mplus_inputs.py   # then run the .inp files in Mplus 8
python scripts/05_figures.py

python -m pytest tests/
```

Synthetic runs write to `results/synthetic/`, so they never overwrite real results.

## Software

Python 3.10+ (pandas, NumPy, SciPy, scikit-learn, matplotlib) and **Mplus 8.11** for all latent-variable models.

## Citation

If you use this code, please cite:

> Ekabe, D. E., & Cassady, J. C. (2027, April 14–18). *A person-centered approach to achievement goals and distal outcomes among U.S. undergraduates* [Virtual paper presentation]. American Educational Research Association Annual Meeting, Toronto, ON, Canada.

Code is released under the MIT License (see [LICENSE](LICENSE)). Results and text are © the authors.
