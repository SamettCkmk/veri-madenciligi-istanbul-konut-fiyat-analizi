"""K-Means ile konut segmentasyonu."""
from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler

SEGMENT_COLS = ["price", "gross_sqm", "building_age", "total_rooms", "price_per_sqm"]


def segment_matrix(df: pd.DataFrame) -> np.ndarray:
    """Çarpık dağılımlar için log dönüşümü + standartlaştırma."""
    X = df[SEGMENT_COLS].astype(float).copy()
    for c in ["price", "gross_sqm", "price_per_sqm"]:
        X[c] = np.log1p(X[c])
    X["building_age"] = np.log1p(X["building_age"])
    return StandardScaler().fit_transform(X)


def choose_k(X: np.ndarray, ks=range(2, 9), seed: int = 42) -> pd.DataFrame:
    """Her k için inertia ve silhouette (büyük veride örneklemeyle)."""
    rows = []
    for k in ks:
        km = KMeans(n_clusters=k, n_init=10, random_state=seed).fit(X)
        rows.append({"k": k, "inertia": km.inertia_,
                     "silhouette": silhouette_score(X, km.labels_, sample_size=min(5000, len(X)), random_state=seed)})
    return pd.DataFrame(rows).set_index("k")


def fit_segments(X: np.ndarray, k: int, seed: int = 42) -> np.ndarray:
    return KMeans(n_clusters=k, n_init=10, random_state=seed).fit_predict(X)
