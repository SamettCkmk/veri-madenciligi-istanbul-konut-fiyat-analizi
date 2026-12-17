"""Regresyon modelleri ve karşılaştırma."""
from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.compose import TransformedTargetRegressor
from sklearn.ensemble import HistGradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_absolute_percentage_error, r2_score
from sklearn.pipeline import Pipeline

from src.features import build_preprocessor


def make_models() -> dict:
    return {
        "Linear Regression": LinearRegression(),
        "Random Forest": RandomForestRegressor(n_estimators=200, min_samples_leaf=2, n_jobs=-1, random_state=42),
        "Gradient Boosting": HistGradientBoostingRegressor(max_iter=400, learning_rate=0.08, random_state=42),
    }


def evaluate_models(X_train, y_train, X_test, y_test):
    """Her modeli log(fiyat) üzerinde eğitir, TL ölçeğinde değerlendirir.

    Döner: (metrik DataFrame'i [RMSE, MAE, R2, MAPE], {isim: eğitilmiş Pipeline}).
    """
    rows, fitted = [], {}
    for name, reg in make_models().items():
        model = Pipeline([
            ("prep", build_preprocessor()),
            ("reg", TransformedTargetRegressor(reg, func=np.log1p, inverse_func=np.expm1)),
        ])
        model.fit(X_train, y_train)
        pred = model.predict(X_test)
        rows.append({
            "Model": name,
            "RMSE": float(np.sqrt(np.mean((y_test - pred) ** 2))),
            "MAE": float(mean_absolute_error(y_test, pred)),
            "R2": float(r2_score(y_test, pred)),
            "MAPE": float(mean_absolute_percentage_error(y_test, pred)),
        })
        fitted[name] = model
    return pd.DataFrame(rows).set_index("Model"), fitted
