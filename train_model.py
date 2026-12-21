"""Trains the prediction models from data/earnings_dataset.csv.gz.

Run after build_dataset.py:
    python train_model.py

Saves models/earnings_model.joblib (used by the website and alerts) and
models/metrics.json (the test results, readable in any text editor).
"""

from __future__ import annotations

import sys

import pandas as pd

from build_dataset import OUTPUT_PATH
from ml import METRICS_PATH, MODEL_PATH, save_bundle, train


def main() -> int:
    if not OUTPUT_PATH.exists():
        print(f"{OUTPUT_PATH} not found. Run: python build_dataset.py")
        return 1

    dataset = pd.read_csv(OUTPUT_PATH)
    print(f"Training on {len(dataset):,} reports from {dataset['symbol'].nunique()} stocks...")
    bundle = train(dataset)
    save_bundle(bundle)

    print(f"\nSaved model to {MODEL_PATH}")
    print(f"Saved test results to {METRICS_PATH}\n")
    print(f"Tested on reports from {bundle['test_start']} onward (never seen during training):")
    m = bundle["metrics"]
    if "beat" in m:
        b = m["beat"]
        print(f"  Beat model:      accuracy {b['model_accuracy']:.1f}% "
              f"(always guessing the majority: {b['always_guess_majority_accuracy']:.1f}%), "
              f"AUC {b.get('model_auc', float('nan')):.3f} vs baseline {b.get('baseline_auc', float('nan')):.3f}")
    if "up" in m:
        u = m["up"]
        print(f"  Direction model: accuracy {u['model_accuracy']:.1f}% "
              f"(always guessing the majority: {u['always_guess_majority_accuracy']:.1f}%), "
              f"AUC {u.get('model_auc', float('nan')):.3f} (0.5 = coin flip)")
    if "move" in m:
        v = m["move"]
        print(f"  Size model:      average error {v['model_mae']:.2f} pts "
              f"vs baseline {v['baseline_mae']:.2f} pts")
    return 0


if __name__ == "__main__":
    sys.exit(main())
