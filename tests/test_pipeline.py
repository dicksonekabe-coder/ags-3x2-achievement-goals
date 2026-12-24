"""Basic checks that the screening rules and helper math behave as intended.

Run with:  python -m pytest tests/
"""
import importlib.util
import sys
from pathlib import Path

import numpy as np
import pandas as pd

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))


def load(name):
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


careless = load("01_careless_responding")
elev = load("03_elevation_shape")
synth = load("00_make_synthetic_data")


def test_flag_rules():
    ind = pd.DataFrame({
        "ls_agq": [18, 5, 5, 5],
        "ls_cta": [3, 25, 4, 4],
        "eo": [np.nan, 0.9, 0.1, 0.9],
        "syn": [0.5, -0.1, 0.4, 0.5],
        "pD": [0.5, 0.0005, 0.0001, 0.5],
    })
    f = careless.apply_rules(ind)
    assert f.LS.tolist() == [1, 1, 0, 0]
    assert f.EO.tolist() == [0, 0, 1, 0]        # missing even-odd is not flagged
    assert f.PS.tolist() == [0, 1, 0, 0]
    assert f.MD.tolist() == [0, 1, 1, 0]
    assert f.n_flags.tolist() == [1, 3, 2, 0]


def test_elevation_shape_matches_paper():
    e, s = elev.decompose(elev.PROFILE_MEANS)
    assert round(100 * e, 1) == 90.8
    assert round(100 * s, 1) == 9.2


def test_synthetic_layout():
    df = synth.simulate(n=60, n_careless=3, seed=1)
    assert df.shape == (60, 58)
    assert df[["tap", "tav", "sap", "sav", "oap", "oav"]].stack().between(1, 7).all()
