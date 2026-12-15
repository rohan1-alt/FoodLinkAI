# FoodLinkAI research track: ML vs DL for verified pickup prediction

This is **experimental research code**, isolated from the live FastAPI service. It does not change deployed matching or food-safety rules.

## Research question
Can features **available at the time of a claim** predict whether a food pickup will eventually be verified? Compare logistic regression, random forest, histogram gradient boosting, and an optional PyTorch multilayer perceptron. Evaluate against the *existing* deterministic ranking heuristic in a future prospective matching study, using actual rescue rate and time-to-pickup.

**Do not call this a food freshness predictor.** A QR-confirmed pickup is not laboratory evidence of food safety. The current app has no validated food-safety labels or sensor readings.

## Real-world data required

Supply a consented and de-identified CSV, **one row per finalized claim**, containing:

| Column | Description |
| --- | --- |
| `donor_id` | Consistent pseudonymous donor group; used only for splitting, never as a feature |
| `successful_pickup` | Binary outcome: 1 = verified completed; 0 = finalized failed/cancelled/expired claim. Exclude pending |
| `hours_to_expiry_at_claim` | Time remaining at moment of claim; must not be recomputed with current time |
| `quantity_kg` | Standardized mass in kilograms (not meals or unknown units) |
| `is_perishable` | Recorded 0/1 classification |
| `distance_km` | Estimated donor to claimant distance known at claim time |
| `eta_minutes` | Travel-time estimate known at claim time |
| `recipient_prior_completed` | Number of previously finished claims *before* this claim |
| `recipient_prior_cancelled` | Number of previously finalized failed claims *before* this claim |
| `recipient_role` | `ngo` or `volunteer` |

Avoid using `pickup_code`, future claim status, completion timestamps, outcome-derived urgency, or recipient aggregate statistics computed from the *entire* data history: those introduce leakage. **The existing DB cannot yet provide every field at claim time**, and it has no defined failed/cancelled lifecycle or completed-at timestamp. Instrument those events first. Do not infer failures from pending records.

Ensure that consent, retention, and anonymization are appropriate for the people and organizations involved. Report the population, period, unit definitions, and missingness in the paper. For time-based deployment claims, perform a *second*, chronological out-of-time experiment.

## Run locally

```bash
pip install -r requirements.txt
python -m pip install torch pytest   # optional DL and tests
python -m pytest -q research/tests
python research/benchmark.py --data path/to/real_finalized_claims.csv --output research/results
python research/benchmark.py --data path/to/real_finalized_claims.csv --output research/results_dl --torch
```

Output includes `metrics.json`, a selected serialized model, test confusion matrix, ROC-AUC, PR-AUC, F1, precision, recall, accuracy, Brier score, and the validation-selected decision threshold. Save provenance of the dataset and Git commit with any reported experiment. The script does NOT generate labels or a claimed 90% result.

### Evaluation safeguards

1. Train/validation/test donors are disjoint (approximately 64/16/20% of data, with group-dependent counts). No test labels guide model choice or thresholds.
2. Preprocessing is fitted on training data only.
3. Seed is fixed at 42. PyTorch uses AdamW with early stopping on validation loss.
4. Compare all models on the same held-out donors and disclose class prevalence; plain accuracy can be misleading for imbalanced outcomes.
5. Aim for **>90%** only as a pre-registered *target*, not a promised result. Evaluate a second prospective or time-based cohort before deploying.
6. Feature importance, subgroup disparities, calibration curves, CI intervals and a randomized/stepped rollout are required for strong applied research.

### Required product work

- Implement explicit claim states `pending, completed, cancelled, expired` with timestamps and verified actor identity.
- Store a claim-time snapshot of travel ETA, distance, expiry horizon, recipient history, and capacity.
- Log donor offers which were *never claimed*; predicting only claimed outcomes cannot tell whether a candidate would have accepted an offer.
- Make sure completed events are QR-verified and audited; avoid storing identifying location data in research exports.
- Define rescue performance metrics: verified rescue ratio, kilograms actually delivered, hours saved, missed-pickup rate, and distribution fairness.
- Keep hard food-safety eligibility rules and expiry validation outside any ML risk score; human review for ambiguous items.

See [PAPER_DRAFT.md](PAPER_DRAFT.md) for the study narrative and experiment tables to populate **after** data collection.
