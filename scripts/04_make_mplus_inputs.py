"""Step 4: write every Mplus input file used in the paper.

All inputs share one VARIABLE block, so they are generated here rather than
edited by hand. Run this once; then copy the mplus/ folder next to ags.dat
(or set DATA_NAME below) and run the .inp files in Mplus 8.

Folders written:
  mplus/01_cfa          measurement models for the AGQ and the CTAS-2
  mplus/02_lpa          LPA enumeration (1-6 profiles) and the 3-profile BCH model
  mplus/03_fmm          dimensional and hybrid factor mixture models
  mplus/04_sem          six goal factors predicting GPA and test anxiety
  mplus/05_sensitivity  key models without the cases flagged for careless responding

Usage:
    python scripts/04_make_mplus_inputs.py [--data-name ags.dat]
"""
import argparse

import pandas as pd

import config as C

# Used only if results/careless_responding_flags.csv has not been created yet:
# IDs flagged on 2+ careless-responding indicators in the analytic file.
DEFAULT_FLAGGED_IDS = [8, 14, 117, 129, 135, 150, 176, 197, 203]

NAMES = """  NAMES =
    cgpa ctam plat id
    ta1-ta3 tv1-tv3 sa1-sa3 sv1-sv3 oa1-oa3 ov1-ov3
    ca1-ca25
    tap tav sap sav oap oav map mav pap pav elev;
  MISSING ARE ALL (-999);
  IDVARIABLE = id;
"""
SUBS = "tap tav sap sav oap oav"
TWO_FACTORS = """  fi BY tap* tav sap sav;          ! intrapersonal goals
  fo BY oap* (L1)                   ! other-based goals; two indicators,
        oav  (L1);                  ! loadings held equal (avoids a Heywood case)
  fi@1; fo@1;
  fi WITH fo;
"""
ONE_FACTOR = """  f BY tap* tav sap sav oap oav;
  f@1;
"""


def useobs(ids):
    """USEOBSERVATIONS line that drops the given IDs (wrapped under 90 chars)."""
    parts = [f"id NE {i}" for i in ids]
    lines, cur = [], "  USEOBSERVATIONS = "
    for k, p in enumerate(parts):
        piece = p + (" AND" if k < len(parts) - 1 else ";")
        if len(cur) + len(piece) + 1 > 85:
            lines.append(cur.rstrip())
            cur = "     "
        cur += piece + " "
    lines.append(cur.rstrip())
    return "\n".join(lines) + "\n"


def inp(title, data, variable, analysis, model, output):
    text = (f"TITLE: {title}\nDATA: FILE = {data};\nVARIABLE:\n{NAMES}{variable}"
            f"ANALYSIS:\n{analysis}MODEL:\n{model}OUTPUT: {output}\n")
    for line in text.splitlines():
        assert len(line) <= 90, f"Mplus line over 90 characters: {line}"
    return text


def mixture(k, starts="2000 500", stit="50"):
    return (f"  TYPE = MIXTURE;\n  ESTIMATOR = MLR;\n  STARTS = {starts};\n"
            f"  STITERATIONS = {stit};\n  PROCESSORS = 4;\n")


def hybrid_model(k, factors):
    """Class-varying intercepts; loadings, variances, residuals equal across classes.

    Factor means are fixed at 0 in every class. Freeing them as well is not
    identified alongside class-varying intercepts (Mplus fixes them but still
    counts them, which inflates BIC).
    """
    body = TWO_FACTORS if factors == 2 else ONE_FACTOR
    means = "[fi@0 fo@0];" if factors == 2 else "[f@0];"
    body = "  %OVERALL%\n" + body
    for c in range(1, k + 1):
        body += f"  %c#{c}%\n  [{SUBS}];\n  {means}\n"
    return body


def build(data, flagged):
    files = {}
    # ---- 01 CFA
    agq_use = "  USEVARIABLES = ta1-ov3;\n  CATEGORICAL = ta1-ov3;\n"
    six = ("  TAP BY ta1-ta3;\n  TAV BY tv1-tv3;\n  SAP BY sa1-sa3;\n"
           "  SAV BY sv1-sv3;\n  OAP BY oa1-oa3;\n  OAV BY ov1-ov3;\n")
    files["01_cfa/agq_1factor_wlsmv.inp"] = inp(
        "AGQ one general goal factor (WLSMV, items ordinal)", data, agq_use,
        "  ESTIMATOR = WLSMV;\n  PARAMETERIZATION = DELTA;\n", "  g BY ta1-ov3;\n", "STDYX SAMPSTAT;")
    files["01_cfa/agq_6factor_wlsmv.inp"] = inp(
        "AGQ 3 x 2 six-factor model (WLSMV, items ordinal)", data, agq_use,
        "  ESTIMATOR = WLSMV;\n  PARAMETERIZATION = DELTA;\n", six, "STDYX SAMPSTAT;")
    files["01_cfa/agq_6factor_mlr.inp"] = inp(
        "AGQ 3 x 2 six-factor model (MLR robustness check)", data,
        "  USEVARIABLES = ta1-ov3;\n", "  ESTIMATOR = MLR;\n", six, "STDYX;")
    cta_use = "  USEVARIABLES = ca1-ca25;\n"
    fac = {k: " ".join(f"ca{i}" for i in v) for k, v in C.CTA_FACTORS.items()}
    files["01_cfa/cta_1factor_mlr.inp"] = inp(
        "CTA one-factor model (MLR)", data, cta_use, "  ESTIMATOR = MLR;\n",
        "  cta BY ca1-ca25;\n", "STDYX;")
    three = "".join(f"  {k[:4]} BY {v};\n" for k, v in fac.items())
    files["01_cfa/cta_3factor_mlr.inp"] = inp(
        "CTA three correlated factors (MLR)", data, cta_use, "  ESTIMATOR = MLR;\n", three, "STDYX;")
    bif = ("  g BY ca1* ca2-ca25;\n" + "".join(f"  {k[:4]} BY {v.split()[0]}* {' '.join(v.split()[1:])};\n"
                                              for k, v in fac.items())
           + "  g@1; arou@1; worr@1; inco@1;\n  g WITH arou@0 worr@0 inco@0;\n"
           "  arou WITH worr@0 inco@0;\n  worr WITH inco@0;\n")
    files["01_cfa/cta_bifactor_mlr.inp"] = inp(
        "CTA bifactor: general + three specific factors (MLR)", data, cta_use,
        "  ESTIMATOR = MLR;\n", bif, "STDYX;")

    # ---- 02 LPA (class-invariant variances)
    for k in range(1, 7):
        files[f"02_lpa/lpa_{k}profile.inp"] = inp(
            f"LPA {k} profile(s), class-invariant variances", data,
            f"  USEVARIABLES = {SUBS};\n  CLASSES = c({k});\n",
            mixture(k, "800 200", "10"), "  %OVERALL%\n", "TECH11;" if k > 1 else "SAMPSTAT;")
    lpa_bch_var = f"  USEVARIABLES = {SUBS};\n  AUXILIARY = cgpa (BCH) ctam (BCH);\n  CLASSES = c(3);\n"
    files["02_lpa/lpa_3profile_bch.inp"] = inp(
        "3-profile LPA with BCH distal outcomes (GPA, test anxiety)", data, lpa_bch_var,
        mixture(3, "800 200", "10"), "  %OVERALL%\n", "TECH11;")

    # ---- 03 FMM
    files["03_fmm/fmm_1class_1factor.inp"] = inp(
        "Dimensional model: 1 class x 1 factor", data, f"  USEVARIABLES = {SUBS};\n",
        "  ESTIMATOR = MLR;\n", ONE_FACTOR, "STDYX;")
    files["03_fmm/fmm_1class_2factor.inp"] = inp(
        "Dimensional model: 1 class x 2 factors", data, f"  USEVARIABLES = {SUBS};\n",
        "  ESTIMATOR = MLR;\n", TWO_FACTORS, "STDYX;")
    for k in (2, 3, 4):
        for f in (1, 2):
            files[f"03_fmm/hybrid_{k}class_{f}factor.inp"] = inp(
                f"Hybrid FMM: {k} classes x {f} factor(s), class-varying intercepts", data,
                f"  USEVARIABLES = {SUBS};\n  CLASSES = c({k});\n",
                mixture(k), hybrid_model(k, f), "TECH1 TECH11;")

    # ---- 04 SEM
    sem_model = six.replace("TAP", "TAPf").replace("TAV", "TAVf").replace("SAP", "SAPf") \
                   .replace("SAV", "SAVf").replace("OAP", "OAPf").replace("OAV", "OAVf")
    sem_model += "  cgpa ctam ON TAPf TAVf SAPf SAVf OAPf OAVf;\n  cgpa WITH ctam;\n"
    sem_var = "  USEVARIABLES = ta1-ov3 cgpa ctam;\n"
    files["04_sem/sem_goals_gpa_cta.inp"] = inp(
        "SEM: six goal factors predicting GPA and CTA", data, sem_var,
        "  ESTIMATOR = MLR;\n", sem_model, "STDYX;")

    # ---- 05 Sensitivity: same models without flagged cases
    drop = useobs(flagged)
    n_left = "N minus flagged cases"
    files["05_sensitivity/sens_lpa_3profile_bch.inp"] = inp(
        f"SENSITIVITY ({n_left}): 3-profile LPA with BCH", data, lpa_bch_var + drop,
        mixture(3, "800 200", "10"), "  %OVERALL%\n", "TECH11;")
    files["05_sensitivity/sens_fmm_1class_2factor.inp"] = inp(
        f"SENSITIVITY ({n_left}): 1 class x 2 factors", data,
        f"  USEVARIABLES = {SUBS};\n" + drop, "  ESTIMATOR = MLR;\n", TWO_FACTORS, "STDYX;")
    files["05_sensitivity/sens_hybrid_3class_2factor.inp"] = inp(
        f"SENSITIVITY ({n_left}): hybrid 3 classes x 2 factors", data,
        f"  USEVARIABLES = {SUBS};\n  CLASSES = c(3);\n" + drop, mixture(3),
        hybrid_model(3, 2), "TECH1;")
    files["05_sensitivity/sens_sem_goals_gpa_cta.inp"] = inp(
        f"SENSITIVITY ({n_left}): SEM", data, sem_var + drop,
        "  ESTIMATOR = MLR;\n", sem_model, "STDYX;")
    return files


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-name", default="ags.dat",
                    help="file name (or path) Mplus should read, relative to each .inp")
    a = ap.parse_args()

    flags_file = C.RESULTS_DIR / "careless_responding_flags.csv"
    if flags_file.exists():
        f = pd.read_csv(flags_file)
        flagged = f.loc[f.n_flags >= C.MIN_FLAGS, "id"].astype(int).tolist()
        print(f"Using {len(flagged)} flagged IDs from {flags_file.name}")
    else:
        flagged = DEFAULT_FLAGGED_IDS
        print(f"{flags_file.name} not found; using the default {len(flagged)} flagged IDs")

    for rel, text in build(a.data_name, flagged).items():
        path = C.MPLUS_DIR / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
    print(f"Wrote Mplus inputs to {C.MPLUS_DIR}")


if __name__ == "__main__":
    main()
