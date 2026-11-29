# Model Evaluation Report

All metrics below are directly measured outputs recorded in `backend/app/services/ml/saved_models/uci_benchmark_metadata.json` and `backend/app/services/ml/saved_models/model_metadata.json`, served live by `GET /api/v1/admin/ml-evaluation`.

---

## 1. Public Benchmark: UCI SMS Spam Collection (`ScamAlert-UCI-Binary-v1.0`)

- **Evaluation Protocol:** Exact text deduplication BEFORE stratified splitting (70% train / 15% validation / 15% held-out test, seed `42`). Zero synthetic samples mixed.
- **Sample Counts:**
  - Raw messages: `5,574`
  - Exact duplicates removed: `469`
  - Deduplicated corpus: `5,105` (`3,573` train / `766` val / `766` test)

### Measured Held-Out Test Metrics
| Metric | Value |
|---|---|
| Validation Accuracy | `98.30%` (`0.9830`) |
| **Test Accuracy** | **`98.96%`** (`0.9896`) |
| Precision (Spam) | `95.60%` (`0.9560`) |
| Recall (Spam) | `95.60%` (`0.9560`) |
| F1-Score (Spam) | `95.60%` (`0.9560`) |
| ROC-AUC | `0.9942` |
| PR-AUC | `0.9782` |
| Mean Inference Latency | `0.0717 ms / message` |

### Test Confusion Matrix (`n = 766`)
| Actual \ Predicted | Ham (0) | Spam (1) |
|---|---|---|
| **Ham (Actual)** | **671** (TN) | 4 (FP) |
| **Spam (Actual)** | 4 (FN) | **87** (TP) |

---

## 2. Indian Typology Multiclass Model (`ScamAlert-LogReg-Ensemble-v2.1`)

- **Scope & Limitations:** Trained on 220 curated synthetic Indian-context examples across 7 classes (`176` train / `44` test stratified split). Because this sample size is small and domain-specific, it is reported separately from the 5,105-message UCI benchmark.

### Measured Metrics
| Metric | Value |
|---|---|
| Holdout Accuracy (20% split, `n = 44`) | `93.18%` (`0.9318`) |
| 5-Fold Cross-Validation Mean Accuracy | `90.94% ± 2.65%` |
| Weighted Precision | `94.64%` (`0.9464`) |
| Weighted Recall | `93.18%` (`0.9318`) |
| Weighted F1-Score | `93.04%` (`0.9304`) |
| Macro Precision / Recall / F1 | `0.9439` / `0.9286` / `0.9270` |
| Weighted OvR ROC-AUC | `0.9952` |
| Mean Inference Latency | `0.2066 ms / message` |

### Observed Holdout Error Analysis (`41/44` correct, `3` misclassifications)
- `2` `job_scam` messages misclassified as `investment_ponzi`
- `1` `loan_blackmail` message misclassified as `phishing`

---

## 3. Verification Commands

Re-run offline training and evaluation cleanly from `backend/`:
```powershell
python -c "from app.services.ml.classifier import train_and_save_model, train_uci_binary_benchmark; import json; print(json.dumps(train_uci_binary_benchmark(), indent=2))"
```
