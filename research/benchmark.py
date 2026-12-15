"""Reproducible FoodLinkAI claim-outcome benchmark.

Only use finalized REAL claims. Never use fabricated labels for paper results.
Run: python research/benchmark.py --data research/claims.csv --output research/results
Optional DL: append --torch (requires PyTorch).
"""
from __future__ import annotations

import argparse
import json
import random
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier, HistGradientBoostingClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score, average_precision_score, brier_score_loss, confusion_matrix,
    f1_score, precision_score, recall_score, roc_auc_score,
)
from sklearn.model_selection import GroupShuffleSplit
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

SEED = 42
NUMERIC = [
    "hours_to_expiry_at_claim", "quantity_kg", "is_perishable",
    "distance_km", "eta_minutes", "recipient_prior_completed",
    "recipient_prior_cancelled",
]
CATEGORICAL = ["recipient_role"]
FEATURES = NUMERIC + CATEGORICAL
REQUIRED = FEATURES + ["donor_id", "successful_pickup"]


def read_claims(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path)
    missing = sorted(set(REQUIRED).difference(df.columns))
    if missing:
        raise ValueError(f"Missing required columns: {missing}")
    if df.empty:
        raise ValueError("CSV has no claim records")
    df = df.copy()
    df["successful_pickup"] = pd.to_numeric(df["successful_pickup"], errors="raise")
    if df["successful_pickup"].isna().any() or not df["successful_pickup"].isin([0, 1]).all():
        raise ValueError("successful_pickup must be 0 or 1; exclude pending claims")
    if df["donor_id"].isna().any():
        raise ValueError("donor_id is required for leakage-resistant splits")
    for feature in NUMERIC:
        df[feature] = pd.to_numeric(df[feature], errors="coerce")
    # Invalid travel times and quantities must never be quietly converted into valid signals.
    for feature in ["hours_to_expiry_at_claim", "quantity_kg", "distance_km", "eta_minutes",
                    "recipient_prior_completed", "recipient_prior_cancelled"]:
        if (df[feature].dropna() < 0).any():
            raise ValueError(f"{feature} cannot be negative")
    if not df["is_perishable"].dropna().isin([0, 1]).all():
        raise ValueError("is_perishable must be 0 or 1")
    return df


def split_groups(df: pd.DataFrame):
    """Disjoint donors for train, validation, test; never tune on test."""
    first = GroupShuffleSplit(n_splits=1, test_size=0.20, random_state=SEED)
    dev_idx, test_idx = next(first.split(df, df["successful_pickup"], df["donor_id"]))
    dev = df.iloc[dev_idx].copy()
    test = df.iloc[test_idx].copy()
    second = GroupShuffleSplit(n_splits=1, test_size=0.20, random_state=SEED + 1)
    tr_idx, val_idx = next(second.split(dev, dev["successful_pickup"], dev["donor_id"]))
    train, val = dev.iloc[tr_idx].copy(), dev.iloc[val_idx].copy()
    for name, part in [("train", train), ("validation", val), ("test", test)]:
        if len(part) < 10 or part["successful_pickup"].nunique() < 2:
            raise ValueError(f"{name} needs >=10 records and both classes; collect more real data")
    assert not (set(train.donor_id) & set(val.donor_id))
    assert not (set(train.donor_id) & set(test.donor_id))
    assert not (set(val.donor_id) & set(test.donor_id))
    return train, val, test


def preprocessing():
    return ColumnTransformer(
        transformers=[
            ("num", Pipeline([
                ("imputer", SimpleImputer(strategy="median", add_indicator=False)),
                ("scaler", StandardScaler()),
            ]), NUMERIC),
            ("cat", Pipeline([
                ("imputer", SimpleImputer(strategy="most_frequent")),
                ("onehot", OneHotEncoder(handle_unknown="ignore", sparse_output=False)),
            ]), CATEGORICAL),
        ],
        sparse_threshold=0,
    )


def score(y, prob, threshold):
    pred = (np.asarray(prob) >= threshold).astype(int)
    return {
        "accuracy": float(accuracy_score(y, pred)),
        "f1": float(f1_score(y, pred, zero_division=0)),
        "precision": float(precision_score(y, pred, zero_division=0)),
        "recall": float(recall_score(y, pred, zero_division=0)),
        "roc_auc": float(roc_auc_score(y, prob)),
        "average_precision": float(average_precision_score(y, prob)),
        "brier_score": float(brier_score_loss(y, prob)),
        "confusion_matrix": confusion_matrix(y, pred, labels=[0, 1]).tolist(),
        "threshold": float(threshold),
    }


def choose_threshold(y, probabilities):
    thresholds = np.arange(0.20, 0.81, 0.05)
    # Threshold selected on validation F1 ONLY. Deterministic tie-breaking.
    return float(max(thresholds, key=lambda t: (f1_score(
        y, np.asarray(probabilities) >= t, zero_division=0), -abs(t - 0.5))))


def train_torch(train_x, train_y, val_x, val_y):
    """Small real PyTorch MLP; early stopping on validation log loss."""
    import torch
    from torch import nn
    from torch.utils.data import TensorDataset, DataLoader

    torch.manual_seed(SEED)
    torch.set_num_threads(1)
    x = torch.tensor(np.asarray(train_x), dtype=torch.float32)
    y = torch.tensor(np.asarray(train_y), dtype=torch.float32).reshape(-1, 1)
    vx = torch.tensor(np.asarray(val_x), dtype=torch.float32)
    vy = torch.tensor(np.asarray(val_y), dtype=torch.float32).reshape(-1, 1)
    net = nn.Sequential(nn.Linear(x.shape[1], 64), nn.ReLU(), nn.Dropout(.15),
                        nn.Linear(64, 32), nn.ReLU(), nn.Linear(32, 1))
    optimizer = torch.optim.AdamW(net.parameters(), lr=0.001, weight_decay=0.01)
    loss_fn = nn.BCEWithLogitsLoss()
    loader = DataLoader(TensorDataset(x, y), batch_size=64, shuffle=True)
    best_loss, best_state, wait = float("inf"), None, 0
    for _ in range(200):
        net.train()
        for xb, yb in loader:
            optimizer.zero_grad()
            loss = loss_fn(net(xb), yb)
            loss.backward()
            nn.utils.clip_grad_norm_(net.parameters(), 1.0)
            optimizer.step()
        net.eval()
        with torch.no_grad():
            val_loss = loss_fn(net(vx), vy).item()
        if val_loss < best_loss - 1e-5:
            best_loss = val_loss
            best_state = {key: value.detach().clone() for key, value in net.state_dict().items()}
            wait = 0
        else:
            wait += 1
        if wait >= 15:
            break
    net.load_state_dict(best_state)
    net.eval()

    def predict(x_arr):
        with torch.no_grad():
            xt = torch.tensor(np.asarray(x_arr), dtype=torch.float32)
            return torch.sigmoid(net(xt)).numpy().ravel()
    return net, predict


def run(data: Path, output: Path, with_torch: bool = False):
    random.seed(SEED)
    np.random.seed(SEED)
    df = read_claims(data)
    train, val, test = split_groups(df)
    output.mkdir(parents=True, exist_ok=True)

    models = {
        "logistic_regression": LogisticRegression(max_iter=2000, class_weight="balanced", random_state=SEED),
        "random_forest": RandomForestClassifier(
            n_estimators=300, min_samples_leaf=3, class_weight="balanced",
            n_jobs=-1, random_state=SEED,
        ),
        "gradient_boosting": HistGradientBoostingClassifier(
            max_iter=150, max_leaf_nodes=15, l2_regularization=1, random_state=SEED,
        ),
    }
    candidates = {}
    for name, estimator in models.items():
        model = Pipeline([("prep", preprocessing()), ("classifier", estimator)])
        model.fit(train[FEATURES], train["successful_pickup"])
        prob = model.predict_proba(val[FEATURES])[:, 1]
        threshold = choose_threshold(val["successful_pickup"], prob)
        candidates[name] = {
            "model": model,
            "threshold": threshold,
            "validation": score(val["successful_pickup"], prob, threshold),
        }

    if with_torch:
        # Fit preprocessing on TRAIN ONLY. Never leak validation or test statistics.
        prep = preprocessing()
        train_x = prep.fit_transform(train[FEATURES])
        val_x = prep.transform(val[FEATURES])
        net, predict = train_torch(
            train_x, train["successful_pickup"].to_numpy(),
            val_x, val["successful_pickup"].to_numpy(),
        )
        val_prob = predict(val_x)
        threshold = choose_threshold(val["successful_pickup"], val_prob)
        candidates["pytorch_mlp"] = {
            "model": (prep, net, predict),
            "threshold": threshold,
            "validation": score(val["successful_pickup"], val_prob, threshold),
        }

    # Select on validation F1; evaluation on the untouched test set happens once.
    winner = max(candidates, key=lambda name: (
        candidates[name]["validation"]["f1"],
        candidates[name]["validation"]["roc_auc"],
    ))
    selected = candidates[winner]
    if winner == "pytorch_mlp":
        import torch
        prep, net, predict = selected["model"]
        test_prob = predict(prep.transform(test[FEATURES]))
        torch.save({"state_dict": net.state_dict(), "input_dim": prep.transform(train[FEATURES]).shape[1]},
                   output / "selected_mlp.pt")
        joblib.dump(prep, output / "selected_preprocessing.joblib")
    else:
        test_prob = selected["model"].predict_proba(test[FEATURES])[:, 1]
        joblib.dump(selected["model"], output / "selected_model.joblib")

    report = {
        "task": "Predict QR-verified pickup among finalized claims (not food safety)",
        "source": str(data),
        "data_kind": "real-world outcomes required; not verified by this script",
        "seed": SEED,
        "feature_columns": FEATURES,
        "split": "donor-group-disjoint, 64%/16%/20% approximately",
        "sizes": {"train": len(train), "validation": len(val), "test": len(test)},
        "prevalence": {
            k: float(part["successful_pickup"].mean())
            for k, part in [("train", train), ("validation", val), ("test", test)]
        },
        "selection_metric": "validation_f1",
        "validation": {name: c["validation"] for name, c in candidates.items()},
        "selected_model": winner,
        "test": score(test["successful_pickup"], test_prob, selected["threshold"]),
        "limitations": [
            "Observational, selected/claimed donations only; not causal.",
            "Verified pickup is not proof food was safely consumed.",
            "Donor-disjoint split does not establish future time transfer.",
            "Do not interpret performance on synthetic or rule-derived labels as real-world accuracy.",
        ],
    }
    (output / "metrics.json").write_text(json.dumps(report, indent=2))
    print(json.dumps(report, indent=2))
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--output", type=Path, default=Path("research/results"))
    parser.add_argument("--torch", action="store_true", help="Include PyTorch deep neural network")
    args = parser.parse_args()
    run(args.data, args.output, args.torch)
