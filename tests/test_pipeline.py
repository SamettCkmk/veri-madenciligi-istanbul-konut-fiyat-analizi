import numpy as np
import pandas as pd

from src import clustering, data, features, models, rules


def make_df(n=300, seed=0):
    r = np.random.default_rng(seed)
    gross = r.integers(50, 250, n).astype(float)
    districts = r.choice(["A", "B", "C"], n)
    age = r.integers(0, 40, n)
    base = pd.Series(districts).map({"A": 150_000, "B": 90_000, "C": 50_000}).to_numpy()
    ppsqm = (base * (1 - age / 100) * r.normal(1, 0.05, n)).round()
    return pd.DataFrame({
        "listing_id": [f"id{i}" for i in range(n)], "price": gross * ppsqm,
        "price_per_sqm": ppsqm.astype(float), "district": districts,
        "neighborhood": r.choice(["x", "y", "z", "w"], n), "rooms": r.integers(1, 5, n),
        "halls": 1, "total_rooms": r.integers(1, 6, n), "gross_sqm": gross, "net_sqm": gross * 0.85,
        "floor": r.integers(0, 10, n).astype(float), "floor_category": None,
        "total_floors": 10.0, "building_age": age, "building_type": None,
        "building_condition": r.choice(["New", "Second-hand", None], n), "heating_type": "Combi Boiler",
        "fuel_type": None, "bathroom_count": 1.0, "furnished": "Unfurnished",
        "usage_status": "Vacant", "is_in_complex": r.integers(0, 2, n), "complex_name": None,
        "orientation": None, "maintenance_fee": np.where(r.random(n) < .5, np.nan, 500.0),
        "credit_eligible": "Eligible", "deed_status": "Land Title", "exchange": "No",
        "last_updated": None, "scraped_at": "2026-01-01",
    })


def test_clean_drops_outliers_keeps_columns():
    df = make_df(50)
    bad = df.iloc[[0]].copy(); bad["listing_id"] = "bad"; bad["price"] = 1.15e10
    out = data.clean(pd.concat([df, bad]))
    assert "bad" not in set(out["listing_id"]) and list(out.columns) == list(df.columns)


def test_split_has_no_target_leakage():
    X_tr, X_te, y_tr, y_te = features.split(make_df())
    assert "price" not in X_tr and "price_per_sqm" not in X_tr
    assert len(X_tr) + len(X_te) == 300 and len(y_tr) == len(X_tr)


def test_evaluate_models_returns_metrics():
    X_tr, X_te, y_tr, y_te = features.split(make_df(400))
    table, fitted = models.evaluate_models(X_tr, y_tr, X_te, y_te)
    assert set(table.columns) == {"RMSE", "MAE", "R2", "MAPE"} and len(fitted) == 3
    assert table["R2"].max() > 0.5


def test_choose_k_finds_three_clusters():
    r = np.random.default_rng(1)
    X = np.vstack([r.normal(c, .2, (150, 2)) for c in (0, 5, 10)])
    assert clustering.choose_k(X, range(2, 6))["silhouette"].idxmax() == 3


def test_rules_find_planted_association():
    df = make_df(600)
    df["price"] = np.where(df["district"] == "A", 2e7, 5e6) + np.random.default_rng(2).normal(0, 1e5, 600)
    r = rules.mine_rules(df, 0.05, 0.7)
    assert any("bolge=Yüksek" in a and "fiyat=Yüksek" in c
               for a, c in zip(r["antecedents"].map(lambda s: " ".join(s)), r["consequents"].map(lambda s: " ".join(s))))
