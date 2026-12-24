"""Shared settings: file paths, variable names, and the item-to-scale map.

Every other script imports from here, so if a column name or path changes,
change it once in this file.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
RESULTS_DIR = ROOT / "results"
FIGURES_DIR = ROOT / "figures"
MPLUS_DIR = ROOT / "mplus"

# The analysis file is not in the repository (see data/README.md).
DATA_FILE = DATA_DIR / "ags.dat"
MISSING = -999

# ---- Column order of ags.dat (58 columns, tab- or space-delimited, no header)
AGQ_ITEMS = (
    [f"ta{i}" for i in (1, 2, 3)] + [f"tv{i}" for i in (1, 2, 3)] +
    [f"sa{i}" for i in (1, 2, 3)] + [f"sv{i}" for i in (1, 2, 3)] +
    [f"oa{i}" for i in (1, 2, 3)] + [f"ov{i}" for i in (1, 2, 3)]
)
CTA_ITEMS = [f"ca{i}" for i in range(1, 26)]
SUBSCALES = ["tap", "tav", "sap", "sav", "oap", "oav"]
COLUMNS = (
    ["cgpa", "ctam", "plat", "id"] + AGQ_ITEMS + CTA_ITEMS +
    SUBSCALES + ["map", "mav", "pap", "pav", "elev"]
)

SUBSCALE_ITEMS = {
    "tap": ["ta1", "ta2", "ta3"],   # task-approach
    "tav": ["tv1", "tv2", "tv3"],   # task-avoidance
    "sap": ["sa1", "sa2", "sa3"],   # self-approach
    "sav": ["sv1", "sv2", "sv3"],   # self-avoidance
    "oap": ["oa1", "oa2", "oa3"],   # other-approach
    "oav": ["ov1", "ov2", "ov3"],   # other-avoidance
}
SUBSCALE_LABELS = {
    "tap": "Task-approach", "tav": "Task-avoidance",
    "sap": "Self-approach", "sav": "Self-avoidance",
    "oap": "Other-approach", "oav": "Other-avoidance",
}

# Three CTA content factors (used only for the even-odd consistency index)
CTA_FACTORS = {
    "arousal": [1, 2, 7, 8, 11],
    "worry": [3, 5, 9, 10, 12, 14, 16, 18, 20, 22, 23],
    "incompetence": [4, 6, 13, 15, 17, 19, 21, 24, 25],
}

AGQ_RANGE = (1, 7)
CTA_RANGE = (1, 4)

# ---- Careless-responding rules (Method, Table 2). A case is flagged as a
# likely careless responder when it trips TWO OR MORE of the four indicators.
LONGSTRING_AGQ_MAX = 18      # identical answer on all 18 AGQ items
LONGSTRING_CTA_MAX = 25      # identical answer on all 25 CTA items
EVEN_ODD_CUTOFF = 0.30       # Spearman-Brown corrected even-odd r below this
SYNONYM_PAIR_R = 0.60        # item pairs correlated above this are "synonyms"
SYNONYM_CUTOFF = 0.0         # within-person synonym r below this
MAHALANOBIS_P = 0.001        # D-squared across all 43 items, p below this
MIN_FLAGS = 2


def results_dir(data_path):
    """Results from the synthetic demo data go to results/synthetic/, never
    over the real results."""
    out = RESULTS_DIR / "synthetic" if "synthetic" in Path(str(data_path)).name else RESULTS_DIR
    out.mkdir(parents=True, exist_ok=True)
    return out
