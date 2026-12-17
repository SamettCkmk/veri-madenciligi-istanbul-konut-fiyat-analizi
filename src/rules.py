"""Apriori ile birliktelik kuralları."""
from __future__ import annotations

import pandas as pd
from mlxtend.frequent_patterns import apriori, association_rules

LABELS = ["Düşük", "Orta", "Yüksek"]
CATEGORICAL = ["heating_type", "building_condition", "furnished", "usage_status",
               "credit_eligible", "exchange"]


def _tercile(s: pd.Series) -> pd.Series:
    """Eşit değerlerde bile 3 dilim üretmek için sıra (rank) üzerinden böler."""
    return pd.qcut(s.rank(method="first"), 3, labels=LABELS)


def to_transactions(df: pd.DataFrame) -> pd.DataFrame:
    """Sürekli değişkenleri terzile böler, kategorikleri 'sütun=değer' bool sütunlarına çevirir."""
    t = pd.DataFrame(index=df.index)
    t["fiyat"] = _tercile(df["price"])
    t["alan"] = _tercile(df["gross_sqm"])
    t["yas"] = pd.cut(df["building_age"], [-1, 0, 10, 1000], labels=["Sıfır", "0-10 yıl", "10+ yıl"])
    t["oda"] = pd.cut(df["total_rooms"], [0, 2, 3, 100], labels=["1-2 oda", "3 oda", "4+ oda"])
    t["bolge"] = df["district"].map(_tercile(df.groupby("district")["price"].median()))
    t["site"] = df["is_in_complex"].map({1: "Siteli", 0: "Siteli Değil"})
    for c in CATEGORICAL:
        t[c] = df[c]
    items = pd.get_dummies(t.astype(object).where(t.notna(), None), prefix_sep="=")
    return items.astype(bool)


def mine_rules(df: pd.DataFrame, min_support: float = 0.05, min_confidence: float = 0.6, max_len: int = 3) -> pd.DataFrame:
    """Kuralları lift'e göre sıralı döndürür (antecedents/consequents frozenset)."""
    freq = apriori(to_transactions(df), min_support=min_support, use_colnames=True, max_len=max_len)
    if freq.empty:
        return pd.DataFrame()
    rules = association_rules(freq, metric="confidence", min_threshold=min_confidence)
    return rules.sort_values("lift", ascending=False).reset_index(drop=True)
