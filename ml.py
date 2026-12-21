"""Machine-learning models trained on S&P 500 earnings history.

Three models, all using only information known BEFORE each report:
1. Beat model:      probability the company beats the EPS estimate.
2. Direction model: probability the stock is up 2 trading days after the report.
3. Size model:      expected size of the 2-day move (in %, either direction).

Honest testing: each model is trained on reports before TEST_START and graded
on reports after it, which it has never seen. It is compared against a simple
baseline. The final saved model is then retrained on all the data.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

MODEL_DIR = Path(__file__).parent / "models"
MODEL_PATH = MODEL_DIR / "earnings_model.joblib"
METRICS_PATH = MODEL_DIR / "metrics.json"
TEST_START = "2023-01-01"
MIN_PRIOR_REPORTS = 4

NUMERIC_FEATURES = [
    "prior_beat_rate", "prior_avg_surprise", "last_surprise", "prior_avg_abs_move",
    "prior_up_rate", "n_prior", "runup_20d_pct", "momentum_60d_pct", "market_20d_pct",
    "pre_vol_pct", "is_after_close",
]

FEATURE_NAMES = {
    "prior_beat_rate": "Past beat rate",
    "prior_avg_surprise": "Average past EPS surprise",
    "last_surprise": "Last EPS surprise",
    "prior_avg_abs_move": "Average past earnings move",
    "prior_up_rate": "How often it rose after past reports",
    "n_prior": "Number of past reports",
    "runup_20d_pct": "Stock run-up in the last 20 days",
    "momentum_60d_pct": "Stock trend over the last 60 days",
    "market_20d_pct": "S&P 500 trend over the last 20 days",
    "pre_vol_pct": "Recent volatility",
    "is_after_close": "Reports after the close",
}


def feature_matrix(df: pd.DataFrame, sectors: list[str]) -> pd.DataFrame:
    X = df.reindex(columns=NUMERIC_FEATURES).apply(pd.to_numeric, errors="coerce").astype(float)
    sector = df["sector"] if "sector" in df.columns else pd.Series("", index=df.index)
    for name in sectors:
        X[f"sector_{name}"] = (sector == name).astype(float).to_numpy()
    return X


def _classifier():
    from sklearn.ensemble import HistGradientBoostingClassifier
    return HistGradientBoostingClassifier(
        max_iter=250, learning_rate=0.05, max_depth=3, min_samples_leaf=50,
        l2_regularization=1.0, early_stopping=False, random_state=0,
    )


def _regressor():
    from sklearn.ensemble import HistGradientBoostingRegressor
    return HistGradientBoostingRegressor(
        loss="absolute_error", max_iter=250, learning_rate=0.05, max_depth=3,
        min_samples_leaf=50, l2_regularization=1.0, early_stopping=False, random_state=0,
    )


def _importance(model, X, y, scoring) -> list[dict]:
    from sklearn.inspection import permutation_importance
    result = permutation_importance(model, X, y, scoring=scoring, n_repeats=5, random_state=0)
    rows = []
    for name, value in zip(X.columns, result.importances_mean):
        label = FEATURE_NAMES.get(name, name.replace("sector_", "Sector: "))
        rows.append({"feature": label, "importance": float(value)})
    rows.sort(key=lambda r: r["importance"], reverse=True)
    return rows[:10]


def _evaluate_classifier(name, model, X_test, y_test, baseline_prob) -> dict:
    from sklearn.metrics import brier_score_loss, roc_auc_score
    prob = model.predict_proba(X_test)[:, 1]
    majority = 1 if y_test.mean() >= 0.5 else 0
    metrics = {
        "test_reports": int(len(y_test)),
        "actual_rate": float(y_test.mean() * 100),
        "model_accuracy": float(((prob >= 0.5).astype(int) == y_test).mean() * 100),
        "always_guess_majority_accuracy": float((y_test == majority).mean() * 100),
        "model_brier": float(brier_score_loss(y_test, prob)),
        "baseline_brier": float(brier_score_loss(y_test, np.clip(baseline_prob, 0, 1))),
    }
    if y_test.nunique() == 2:
        metrics["model_auc"] = float(roc_auc_score(y_test, prob))
        metrics["baseline_auc"] = float(roc_auc_score(y_test, baseline_prob))
    return metrics


def train(dataset: pd.DataFrame) -> dict:
    """Train all three models. Returns a bundle to save with save_bundle()."""
    data = dataset.copy()
    data["date"] = pd.to_datetime(data["date"], errors="coerce")
    data = data[data["date"].notna() & (pd.to_numeric(data["n_prior"], errors="coerce") >= MIN_PRIOR_REPORTS)]
    if data.empty:
        raise ValueError("No usable reports in the dataset.")
    sectors = sorted(str(s) for s in data["sector"].dropna().unique())

    beat_data = data[data["result"].isin(["Beat", "Met", "Miss"])]
    move_data = data[pd.to_numeric(data["move_pct"], errors="coerce").notna()]
    tasks = {
        "beat": (beat_data, (beat_data["result"] == "Beat").astype(int), "classifier"),
        "up": (move_data, (move_data["move_pct"].astype(float) > 0).astype(int), "classifier"),
        "move": (move_data, move_data["move_pct"].astype(float).abs(), "regressor"),
    }

    bundle = {
        "version": 1,
        "trained_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "sectors": sectors,
        "features": None,
        "models": {},
        "metrics": {},
        "importance": {},
        "n_reports": int(len(data)),
        "n_stocks": int(data["symbol"].nunique()) if "symbol" in data.columns else 0,
        "first_date": str(data["date"].min().date()),
        "last_date": str(data["date"].max().date()),
        "test_start": TEST_START,
    }

    for name, (df, y, kind) in tasks.items():
        if len(df) < 200:
            continue
        X = feature_matrix(df, sectors)
        bundle["features"] = list(X.columns)
        y = y.reset_index(drop=True)
        X = X.reset_index(drop=True)
        test = (df["date"] >= pd.Timestamp(TEST_START)).to_numpy()

        if test.sum() >= 50 and (~test).sum() >= 200:
            model = _classifier() if kind == "classifier" else _regressor()
            model.fit(X[~test], y[~test])
            X_test, y_test = X[test], y[test]
            if kind == "classifier":
                train_rate = float(y[~test].mean())
                if name == "beat":
                    baseline = X_test["prior_beat_rate"].fillna(train_rate).to_numpy()
                else:
                    baseline = X_test["prior_up_rate"].fillna(train_rate).to_numpy()
                bundle["metrics"][name] = _evaluate_classifier(name, model, X_test, y_test, baseline)
                scoring = "roc_auc" if y_test.nunique() == 2 else "accuracy"
            else:
                pred = model.predict(X_test)
                baseline = X_test["prior_avg_abs_move"].fillna(float(y[~test].median())).to_numpy()
                bundle["metrics"][name] = {
                    "test_reports": int(len(y_test)),
                    "average_actual_move": float(y_test.mean()),
                    "model_mae": float(np.mean(np.abs(y_test - pred))),
                    "baseline_mae": float(np.mean(np.abs(y_test - baseline))),
                }
                scoring = "neg_mean_absolute_error"
            bundle["importance"][name] = _importance(model, X_test, y_test, scoring)

        final = _classifier() if kind == "classifier" else _regressor()
        final.fit(X, y)
        bundle["models"][name] = final

    # How stocks reacted after beats vs. misses, across the whole S&P 500.
    done = move_data[move_data["result"].isin(["Beat", "Miss"])]
    bundle["conditional"] = {
        result: {
            "reports": int((done["result"] == result).sum()),
            "up_pct": float((done.loc[done["result"] == result, "move_pct"] > 0).mean() * 100),
            "avg_move_pct": float(done.loc[done["result"] == result, "move_pct"].mean()),
        }
        for result in ["Beat", "Miss"]
        if (done["result"] == result).any()
    }
    return bundle


def save_bundle(bundle: dict) -> None:
    import joblib
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(bundle, MODEL_PATH, compress=3)
    summary = {k: v for k, v in bundle.items() if k != "models"}
    METRICS_PATH.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")


def load_bundle() -> dict | None:
    if not MODEL_PATH.exists():
        return None
    try:
        import joblib
        bundle = joblib.load(MODEL_PATH)
    except Exception:
        return None
    if not isinstance(bundle, dict) or not bundle.get("models") or not bundle.get("features"):
        return None
    return bundle


def predict(bundle: dict | None, features: dict | None) -> dict | None:
    """Predictions for one upcoming report. Returns None if no model is available."""
    if not bundle or not features:
        return None
    # The models only learned from stocks with at least MIN_PRIOR_REPORTS past reports.
    if not features.get("n_prior", 0) >= MIN_PRIOR_REPORTS:
        return None
    try:
        X = feature_matrix(pd.DataFrame([features]), bundle["sectors"])
        X = X.reindex(columns=bundle["features"], fill_value=0.0)
        models = bundle["models"]
        out = {}
        if "beat" in models:
            out["p_beat"] = float(models["beat"].predict_proba(X)[0, 1] * 100)
        if "up" in models:
            out["p_up"] = float(models["up"].predict_proba(X)[0, 1] * 100)
        if "move" in models:
            out["expected_move"] = float(max(models["move"].predict(X)[0], 0.0))
        return out or None
    except Exception:
        return None
