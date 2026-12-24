"""Small helpers used by more than one script."""
import numpy as np
import pandas as pd

from config import COLUMNS, DATA_FILE, MISSING


def load_data(path=DATA_FILE):
    """Read ags.dat (no header) and turn the -999 code into missing values."""
    df = pd.read_csv(path, sep=r"\s+", header=None, names=COLUMNS)
    return df.replace(MISSING, np.nan)


def cronbach_alpha(items: pd.DataFrame) -> float:
    """Coefficient alpha on complete cases."""
    x = items.dropna()
    k = x.shape[1]
    return k / (k - 1) * (1 - x.var(ddof=1).sum() / x.sum(axis=1).var(ddof=1))


def mcdonald_omega(items: pd.DataFrame) -> float:
    """Omega-total from a one-factor model fitted to standardized items."""
    from sklearn.decomposition import FactorAnalysis

    x = items.dropna()
    z = (x - x.mean()) / x.std(ddof=1)
    fa = FactorAnalysis(n_components=1).fit(z.values)
    lam = np.abs(fa.components_[0])
    return lam.sum() ** 2 / (lam.sum() ** 2 + fa.noise_variance_.sum())
