"""Veri yükleme ve temizleme."""
from __future__ import annotations

from pathlib import Path

import pandas as pd

RAW_PATH = Path(__file__).resolve().parents[1] / "data" / "raw" / "istanbul_apartments.csv"

# Birim fiyat (TL/m²) bandı: hatalı ilanları (ör. 92 m² için 10 milyar TL) eler.
MIN_PPSQM, MAX_PPSQM = 10_000, 600_000
MIN_SQM, MAX_SQM = 20, 600
MAX_AGE, MAX_ROOMS = 100, 10


def load_raw(path: Path | str = RAW_PATH) -> pd.DataFrame:
    """Ham CSV'yi okur."""
    return pd.read_csv(path)


def clean(df: pd.DataFrame) -> pd.DataFrame:
    """Mantıksız kayıtları eler; eksik sütunlara dokunmaz."""
    ppsqm = df["price"] / df["gross_sqm"]
    mask = (
        ppsqm.between(MIN_PPSQM, MAX_PPSQM)
        & df["gross_sqm"].between(MIN_SQM, MAX_SQM)
        & (df["net_sqm"] <= df["gross_sqm"])
        & (df["building_age"] <= MAX_AGE)
        & (df["total_rooms"] <= MAX_ROOMS)
    )
    return df.loc[mask].drop_duplicates("listing_id").reset_index(drop=True)
