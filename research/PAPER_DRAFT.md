# FoodLinkAI: A Leakage-Aware Hybrid Learning and Optimization Framework for Surplus Food Rescue

**Status:** Research manuscript scaffold. **No measured results are claimed.** Replace placeholders only with experiment outputs from real, consented historical and prospective records.

## Abstract

Food redistribution platforms must coordinate perishable surplus food, recipient availability, and time-constrained pickup. FoodLinkAI is a full-stack donation exchange built using a FastAPI service, a React interface, and PostgreSQL persistence. Its existing system prioritizes donation urgency with a random forest trained on synthetic rule-derived targets, ranks recipients by geographical proximity and historical reliability, and plans small pickup routes with nearest-neighbor and 2-opt heuristics. This paper proposes a leakage-aware experimental extension that predicts verified pickup completion using machine learning and deep learning, while retaining hard food-safety constraints and transparent matching rules. We compare logistic regression, random forests, gradient boosting, and a PyTorch multilayer perceptron using donor-disjoint training, validation, and test partitions. We specify ROC-AUC, PR-AUC, F1, calibrated risk and operational rescue metrics as outcomes. An empirical claim of above 90% classification accuracy is contingent on independently measured, held-out results; no such result is established at manuscript drafting.

**Keywords:** food redistribution; food rescue; machine learning; deep learning; donor-recipient matching; food waste; reproducible evaluation.

## 1. Introduction

Food waste and food insecurity coexist while rescue operations face short shelf-life windows, incomplete availability information, and logistical constraints. Information systems can organize offers and recipients, but an operationally useful AI layer must predict *events that are observable*, not simply reproduce hand-coded labels. Published work addresses donation forecasting and fair allocation in hunger relief supply chains [1], and more recent work has examined dynamic offer scheduling for time-sensitive food rescue [2]. A systematic review emphasizes the need for robust evaluation and fairness analysis in food-bank AI [3]. FoodLinkAI addresses a related setting in a role-based donor–NGO–volunteer platform.

**Research questions:** (RQ1) How accurately can a model predict QR-verified pickup completion among finalized claims? (RQ2) Does a nonlinear ML or DL model outperform a transparent linear baseline on **previously unseen donors**? (RQ3) Does model-assisted ranking improve verified rescue rates and pickup timeliness over the deterministic platform, without creating access disparities?

**Contributions to be established by study:** a versioned event-level dataset with claim-time features; a reproducible ML/DL comparison; leakage-resistant evaluation across donors and time; and an operational assessment of matching and routing. The code implements the **first benchmark**, not yet the prospective claims.

## 2. Existing system and problem

The application currently stores users, food donation offers and claims. It predicts donation urgency based on time-to-expiry, perishability and mass with a random forest. The model's original training targets come from a deterministic formula applied to **mock data**. The original script prints R² from the *training set*, so it does not establish out-of-sample predictive validity or classification accuracy. Recipient ranking is an interpretable weighted combination of proximity and completed/cancelled claim history; routing uses a geographical nearest-neighbor heuristic followed by 2-opt improvement.

We define the new supervised task as `Y=1` if a **finalized claim** has QR-verified pickup, and `Y=0` if the claim was finally cancelled or expired without verification. Pending claims are censored, not negatives. This label is a proxy for pickup verification, **not** for food consumption or safety. The present schema must be extended with finalized unsuccessful outcomes and timing before a real study is possible.

## 3. Proposed architecture

```text
Donor -> Validated donation listing -> Eligibility + expiry guardrail
                                              |
                                       Claim-time event logging
                                              |
                                     Versioned research dataset
                                              |
                         Group-disjoint train / validation / test
                                              |
             Logistic regression | Random forest | Gradient boosting | MLP
                                              |
                 Validation model + threshold selection (F1)
                                              |
                          Locked held-out donor test results
                                              |
                     Audited shadow mode -> prospective study
                                              |
              Hard eligibility filter -> calibrated score -> route plan
                                              |
                  QR verification -> monitored operational outcomes
```

The model predicts `P(Y=1 | X_claim)`, where features `X_claim` comprise expiry hours, quantity in kg, perishability, donor–recipient distance, ETA, role, and historical completed and cancelled claim counts accumulated strictly before the current event.

**ML baselines.** Logistic regression tests a linear signal. Random forest and histogram gradient boosting capture nonlinear relationships and interactions. Missing-value processing and categorical encoding are fitted using training examples only.

**Deep learning.** A multilayer perceptron with hidden widths 64 and 32, ReLU nonlinearities and dropout (0.15) is trained with binary cross-entropy logits loss, AdamW (learning rate 0.001, weight decay 0.01) and gradient clipping (norm 1). Early stopping is based exclusively on validation loss.

**Optimization.** In a future deployment, first eliminate ineligible or unsafe offers. Among eligible recipient candidates, combine calibrated completion probabilities with pickup ETA and capacity constraints, then optimize route lengths using actual road travel time when available. **No ML model should certify food as safe.**

## 4. Experimental methodology

**Data:** Gather real operational events and a documented definition of cancellation/expiry. Exclude pending or unverified records and remove personal identifiers. Reconstruct all model features as they were known *at claim time*. Document sampling, local context, class prevalence, donor and recipient counts, period, missing data, and class imbalance.

**Partitioning:** Assign donors to separate groups: ~64% train, ~16% validation and ~20% held-out test. Fix seed 42, validate grouping, and freeze the test set before modeling. Select the model by validation F1 and tune the decision threshold on validation data only. Conduct a supplementary future-time cohort experiment for temporal robustness. Because a recipient can appear across different donors, also evaluate a recipient-disjoint sensitivity experiment if the dataset supports it.

**Metrics:** Accuracy, precision, recall, F1, ROC-AUC, average precision (PR-AUC), Brier score, and confusion matrix. For a robust submission, estimate confidence intervals with donor-group bootstrap resampling. Always present majority-class baselines and evaluate subgroup performance (e.g. geography and NGO/volunteer type). Evaluate prospective decisions on rescue completion, time-to-pickup, distance traveled, and fairness.

Accuracy is defined as `(TP + TN)/(TP + TN + FP + FN)`; F1 as `2PR/(P+R)`. At an imbalance such as 95% positives, predicting all successes achieves 95% accuracy while offering little decision value. Therefore >90% accuracy alone is not a publishable contribution.

## 5. Results (NOT YET COLLECTED)

| Model | Validation F1 | Held-out accuracy | Held-out F1 | ROC-AUC | PR-AUC |
| --- | ---: | ---: | ---: | ---: | ---: |
| Logistic regression | TBD | TBD | TBD | TBD | TBD |
| Random forest | TBD | TBD | TBD | TBD | TBD |
| Gradient boosting | TBD | TBD | TBD | TBD | TBD |
| PyTorch MLP | TBD | TBD | TBD | TBD | TBD |

**Do not populate this table with metrics from fabricated data or training-set evaluation.** The benchmark emits an audited JSON result once actual labeled records are available.

## 6. Discussion and limitations

Claimed donations are selected by human and platform decisions, so a model trained only on these claims cannot estimate outcomes for unoffered or unclaimed candidate pairings without additional exposure data. QR confirmation verifies a pickup step but cannot verify handling quality, storage temperature or downstream consumption. The study must examine fairness for rural or low-activity NGOs, calibration, missing geolocation, geography shifts, donor cold-start, spurious correlations, and operational latency. Any impact or emissions conversion must document its units and assumptions.

## 7. Conclusion

FoodLinkAI has a functional food donation exchange and heuristic optimization foundations. The proposed research track provides a reproducible supervised benchmark and a plan for prospective evaluation. Whether the system exceeds 90% on any specified metric remains an empirical question; the scientific claim should be tied to measured, independently held-out outcomes and explained operational benefits.

## References

[1] N. Sharmile, I. A. Nuamah, L. Davis, F. Samanlioglu, S. Jiang, and C. Crain, “Predicting and optimizing the fair allocation of donations in hunger relief supply chains,” *International Journal of Forecasting*, vol. 41, issue 1, pp. 31–50, January–March 2025. DOI: 10.1016/j.ijforecast.2024.06.004. https://doi.org/10.1016/j.ijforecast.2024.06.004

[2] S. Lee, V. Manshadi, and D. Saban, “Who to Offer, and When: Redesigning Feeding America's Real-Time Donation Tool,” Stanford Graduate School of Business working paper, October 11, 2025. https://www.gsb.stanford.edu/faculty-research/working-papers/who-offer-when-redesigning-feeding-americas-real-time-donation-tool

[3] Y. Yang, R. An, C. Fang, and D. Ferris, “Artificial Intelligence in Food Bank and Pantry Services: A Systematic Review,” *Nutrients*, vol. 17, no. 9, article 1461, 2025. DOI: 10.3390/nu17091461. https://doi.org/10.3390/nu17091461

[4] scikit-learn documentation, “Common pitfalls and recommended practices,” https://scikit-learn.org/stable/common_pitfalls.html

[5] FoodLinkAI source code, https://github.com/rohan1-alt/FoodLinkAI

**Next study milestone:** event instrumentation and a permissioned real-world dataset. All claims about model ranking, safety, fairness and verified rescue improvement require experiments, not assumptions.
