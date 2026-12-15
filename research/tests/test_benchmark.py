"""Tests exercise experiment mechanics, not scientific performance claims."""
import numpy as np
import pandas as pd
import pytest

from research.benchmark import FEATURES, read_claims, split_groups, run


def example_records():
    rng = np.random.default_rng(42)
    rows = []
    for donor in range(40):
        for claim in range(12):
            rows.append({
                "donor_id": f"donor-{donor}",
                "recipient_role": "ngo" if claim % 2 else "volunteer",
                "hours_to_expiry_at_claim": rng.uniform(2, 30),
                "quantity_kg": rng.uniform(1, 20),
                "is_perishable": int(claim % 2 == 0),
                "distance_km": rng.uniform(.5, 12),
                "eta_minutes": rng.uniform(5, 60),
                "recipient_prior_completed": int(rng.integers(0, 20)),
                "recipient_prior_cancelled": int(rng.integers(0, 10)),
                "successful_pickup": int(claim % 2 == 0),
            })
    return pd.DataFrame(rows)


def test_group_disjoint():
    train, val, test = split_groups(example_records())
    assert not (set(train.donor_id) & set(test.donor_id))
    assert not (set(train.donor_id) & set(val.donor_id))
    assert not (set(val.donor_id) & set(test.donor_id))


def test_reject_invalid_labels(tmp_path):
    df = example_records()
    df.loc[0, "successful_pickup"] = 2
    path = tmp_path / "bad.csv"
    df.to_csv(path, index=False)
    with pytest.raises(ValueError, match="successful_pickup"):
        read_claims(path)


def test_end_to_end_metrics(tmp_path):
    path = tmp_path / "example.csv"
    example_records().to_csv(path, index=False)
    report = run(path, tmp_path / "out", with_torch=False)
    assert report["selected_model"] in report["validation"]
    assert set(["accuracy", "f1", "roc_auc", "confusion_matrix"]).issubset(report["test"])
    assert sum(report["sizes"].values()) == len(example_records())
    assert (tmp_path / "out" / "metrics.json").exists()
