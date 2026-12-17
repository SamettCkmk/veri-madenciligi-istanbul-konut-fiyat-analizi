"""Özellik mühendisliği ve train/test ayrımı."""
from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler, TargetEncoder

TARGET = "price"
# price_per_sqm hedefin türevidir -> sızıntı; id/zaman/serbest metin sütunları da dışarıda.
LEAK_OR_NOISE = ["price", "price_per_sqm", "listing_id", "complex_name",
                 "last_updated", "scraped_at", "orientation", "floor_category"]
NUMERIC = ["gross_sqm", "net_sqm", "total_rooms", "rooms", "halls", "building_age",
           "total_floors", "floor", "bathroom_count", "maintenance_fee", "is_in_complex",
           "net_ratio", "floor_ratio", "maintenance_missing"]
ONEHOT = ["district", "heating_type", "building_condition", "building_type", "fuel_type",
          "furnished", "usage_status", "deed_status", "credit_eligible", "exchange"]
TARGET_ENC = ["neighborhood"]


def add_features(df: pd.DataFrame) -> pd.DataFrame:
    """Türetilmiş özellikler; satır bazlı olduğu için sızıntı oluşturmaz."""
    out = df.copy()
    out["net_ratio"] = out["net_sqm"] / out["gross_sqm"]
    out["floor_ratio"] = out["floor"] / out["total_floors"].replace(0, np.nan)
    out["maintenance_missing"] = out["maintenance_fee"].isna().astype(int)
    return out


def build_preprocessor() -> ColumnTransformer:
    """Tüm öğrenilen dönüşümler burada; Pipeline içinde fit edilir."""
    num = Pipeline([("imp", SimpleImputer(strategy="median")), ("sc", StandardScaler())])
    cat = Pipeline([
        ("imp", SimpleImputer(strategy="constant", fill_value="Missing")),
        ("oh", OneHotEncoder(handle_unknown="ignore", min_frequency=20, sparse_output=False)),
    ])
    tgt = Pipeline([
        ("imp", SimpleImputer(strategy="constant", fill_value="Missing")),
        ("te", TargetEncoder(target_type="continuous", random_state=42)),
    ])
    return ColumnTransformer([("num", num, NUMERIC), ("cat", cat, ONEHOT), ("tgt", tgt, TARGET_ENC)])


def split(df: pd.DataFrame, test_size: float = 0.2, seed: int = 42):
    """Döner: X_train, X_test, y_train, y_test (y TL cinsinden)."""
    feats = add_features(df)
    X = feats.drop(columns=[c for c in LEAK_OR_NOISE if c in feats.columns])
    return train_test_split(X, feats[TARGET], test_size=test_size, random_state=seed)
