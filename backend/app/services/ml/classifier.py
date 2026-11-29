"""Scikit-Learn Machine Learning Classifier for Cyber Fraud Message Detection.

Implements reproducible preprocessing, strict deduplication, stratified train-test splitting,
model training, independent test evaluation, versioned artifact storage, and explainable inference.
"""

from datetime import datetime, timezone
import json
from pathlib import Path
import time
from typing import Any, Dict, List, Optional, Tuple
import joblib
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    average_precision_score,
    classification_report,
    confusion_matrix,
    precision_recall_fscore_support,
    roc_auc_score,
)
from sklearn.model_selection import StratifiedKFold, train_test_split
from sklearn.pipeline import Pipeline
from app.services.ml.dataset import _normalize_text_fingerprint, get_clean_deduplicated_dataset
from app.services.ml.preprocessor import clean_text

MODEL_DIR = Path(__file__).resolve().parent / "saved_models"
MODEL_PATH = MODEL_DIR / "scam_classifier.joblib"
METADATA_PATH = MODEL_DIR / "model_metadata.json"
UCI_MODEL_PATH = MODEL_DIR / "uci_binary_detector.joblib"
UCI_METADATA_PATH = MODEL_DIR / "uci_benchmark_metadata.json"
UCI_DATASET_PATH = Path(__file__).resolve().parents[4] / "ml" / "datasets" / "uci_sms_spam" / "SMSSpamCollection"

CATEGORY_SEVERITY: Dict[str, float] = {
    "benign": 0.05,
    "other": 0.35,
    "job_scam": 0.85,
    "electricity_bill": 0.92,
    "upi_fraud": 0.90,
    "phishing": 0.94,
    "loan_blackmail": 0.98,
    "investment_ponzi": 0.88,
}

CATEGORY_ACTIONS: Dict[str, List[str]] = {
    "electricity_bill": [
        "DO NOT call any mobile phone number mentioned in the SMS.",
        "Verify your electricity bill status exclusively through your official state DISCOM portal or Bijli app.",
        "Power disconnections are never conducted at 9:30 PM without formal written statutory notice.",
        "Report the fraudulent mobile number to the National Cyber Crime portal (1930).",
    ],
    "job_scam": [
        "DO NOT transfer money to 'unlock' tasks or withdraw earned commissions.",
        "No legitimate company pays Rs 3,000-5,000 daily for liking YouTube videos or rating hotels.",
        "Block and report the Telegram user/channel immediately.",
    ],
    "upi_fraud": [
        "DO NOT scan any QR code or enter your 4/6 digit UPI PIN to receive money.",
        "Remember: UPI PIN is ONLY entered when deducting money from your account, never to receive funds.",
        "Reject any pending collect requests on PhonePe, GPay, or Paytm.",
    ],
    "phishing": [
        "DO NOT click on the link or enter net banking credentials, PAN, or OTP.",
        "Banks never request online re-KYC or PAN updates through third-party shortlinks.",
        "If you already entered credentials, immediately freeze your account via official banking app or 1930.",
    ],
    "loan_blackmail": [
        "No police officer or CBI official conducts interrogations or issues arrest warrants over WhatsApp/Skype video calls.",
        "Do not transfer 'RBI verification security deposits'; this is an extortion scam ('Digital Arrest').",
        "Immediately disconnect, block the caller, and file a complaint on cybercrime.gov.in (1930).",
    ],
    "investment_ponzi": [
        "Guaranteed 200-500% returns or daily interest are classic illegal Ponzi schemes.",
        "Verify if the advisor or platform is registered with the Securities and Exchange Board of India (SEBI).",
        "Do not transfer money into personal or mule accounts for stock trading.",
    ],
    "benign": [
        "Message appears to follow standard transactional or personal patterns.",
        "Always practice vigilance and never share OTPs or passwords.",
    ],
    "other": [
        "Exercise caution with unsolicited messages requesting urgent action.",
        "Verify sender authenticity before clicking links or downloading files.",
    ],
}


class ScamMessageClassifier:
    """Production scikit-learn classifier pipeline for multi-class fraud detection."""

    def __init__(self):
        self.pipeline: Optional[Pipeline] = None
        self.metadata: Dict[str, Any] = {}
        self.classes_: List[str] = []

    @property
    def is_trained(self) -> bool:
        """Check if classifier pipeline is in memory or persisted on disk."""
        return self.pipeline is not None or MODEL_PATH.exists()

    def train(self, retrain: bool = False) -> Dict[str, Any]:
        """Train classifier with reproducible preprocessing, deduplication, and independent test evaluation."""
        if not retrain and self.pipeline is not None:
            return self.metadata

        MODEL_DIR.mkdir(parents=True, exist_ok=True)

        raw_texts, raw_labels = get_clean_deduplicated_dataset()
        preprocessed_texts = [clean_text(t) for t in raw_texts]

        # 1. Reproducible train-test split (80% train, 20% test, stratified)
        train_texts, test_texts, train_labels, test_labels = train_test_split(
            preprocessed_texts,
            raw_labels,
            test_size=0.20,
            stratify=raw_labels,
            random_state=42,
        )

        # 2. Pipeline definition
        self.pipeline = Pipeline([
            ("tfidf", TfidfVectorizer(
                ngram_range=(1, 2),
                max_features=5000,
                sublinear_tf=True,
                min_df=1,
            )),
            ("clf", LogisticRegression(
                C=3.0,
                max_iter=1000,
                class_weight="balanced",
                random_state=42,
            )),
        ])

        # 3. 5-Fold Stratified Cross-Validation on the training set
        skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
        cv_scores: List[float] = []
        for fold_train_idx, fold_val_idx in skf.split(train_texts, train_labels):
            fold_x_tr = [train_texts[i] for i in fold_train_idx]
            fold_y_tr = [train_labels[i] for i in fold_train_idx]
            fold_x_va = [train_texts[i] for i in fold_val_idx]
            fold_y_val = [train_labels[i] for i in fold_val_idx]

            fold_pipe = Pipeline([
                ("tfidf", TfidfVectorizer(ngram_range=(1, 2), max_features=5000, sublinear_tf=True)),
                ("clf", LogisticRegression(C=3.0, max_iter=1000, class_weight="balanced", random_state=42)),
            ])
            fold_pipe.fit(fold_x_tr, fold_y_tr)
            fold_preds = fold_pipe.predict(fold_x_va)
            cv_scores.append(float(accuracy_score(fold_y_val, fold_preds)))

        # 4. Train pipeline on full training split
        self.pipeline.fit(train_texts, train_labels)
        self.classes_ = list(self.pipeline.named_steps["clf"].classes_)

        # 5. Independent evaluation on held-out test split (NO leakage)
        t_start = time.perf_counter()
        test_predictions = self.pipeline.predict(test_texts)
        test_probs = self.pipeline.predict_proba(test_texts)
        avg_latency_ms = ((time.perf_counter() - t_start) * 1000.0) / max(1, len(test_texts))

        precision, recall, f1, _ = precision_recall_fscore_support(
            test_labels, test_predictions, average="weighted", zero_division=0
        )
        macro_prec, macro_rec, macro_f1, _ = precision_recall_fscore_support(
            test_labels, test_predictions, average="macro", zero_division=0
        )
        test_accuracy = float(accuracy_score(test_labels, test_predictions))

        conf_mat = confusion_matrix(test_labels, test_predictions, labels=self.classes_).tolist()
        report = classification_report(test_labels, test_predictions, labels=self.classes_, zero_division=0, output_dict=True)

        # Compute multiclass ROC-AUC (OvR) and per-class FP/FN counts
        try:
            roc_auc_ovr = float(roc_auc_score(test_labels, test_probs, multi_class="ovr", average="weighted", labels=self.classes_))
        except Exception:
            roc_auc_ovr = None

        cm_arr = np.array(conf_mat)
        fp_by_class = {
            cls_name: int(cm_arr[:, idx].sum() - cm_arr[idx, idx])
            for idx, cls_name in enumerate(self.classes_)
        }
        fn_by_class = {
            cls_name: int(cm_arr[idx, :].sum() - cm_arr[idx, idx])
            for idx, cls_name in enumerate(self.classes_)
        }

        now_iso = datetime.now(timezone.utc).isoformat()

        self.metadata = {
            "model_version": "ScamAlert-LogReg-Ensemble-v2.1",
            "dataset_origin": "Curated Indian-Context Fraud Corpus (Separated from Public UCI Benchmark)",
            "trained_at": now_iso,
            "total_samples": len(raw_texts),
            "train_samples": len(train_texts),
            "test_samples": len(test_texts),
            "classes": self.classes_,
            "classes_count": len(self.classes_),
            "accuracy": round(test_accuracy, 4),
            "precision": round(float(precision), 4),
            "recall": round(float(recall), 4),
            "f1_score": round(float(f1), 4),
            "cv_5fold_mean_accuracy": round(float(np.mean(cv_scores)), 4),
            "cv_5fold_std_accuracy": round(float(np.std(cv_scores)), 4),
            "test_accuracy": round(test_accuracy, 4),
            "precision_weighted": round(float(precision), 4),
            "recall_weighted": round(float(recall), 4),
            "f1_score_weighted": round(float(f1), 4),
            "precision_macro": round(float(macro_prec), 4),
            "recall_macro": round(float(macro_rec), 4),
            "f1_score_macro": round(float(macro_f1), 4),
            "roc_auc_ovr_weighted": round(roc_auc_ovr, 4) if roc_auc_ovr is not None else None,
            "avg_inference_latency_ms": round(avg_latency_ms, 4),
            "false_positives_by_class": fp_by_class,
            "false_negatives_by_class": fn_by_class,
            "confusion_matrix": conf_mat,
            "classification_report": report,
        }

        # 6. Save versioned artifacts
        joblib.dump(self.pipeline, MODEL_PATH)
        with open(METADATA_PATH, "w", encoding="utf-8") as f:
            json.dump(self.metadata, f, indent=2)

        return self.metadata

    def load(self) -> None:
        """Load trained model or train if not present."""
        if MODEL_PATH.exists() and METADATA_PATH.exists():
            try:
                self.pipeline = joblib.load(MODEL_PATH)
                with open(METADATA_PATH, "r", encoding="utf-8") as f:
                    self.metadata = json.load(f)
                self.classes_ = self.metadata.get("classes", [])
                return
            except Exception as e:
                print(f"[ScamMessageClassifier] Failed to load cached model: {e}. Retraining...")

        self.train()

    def predict(self, text: str) -> Dict[str, Any]:
        """Classify message and generate explainable risk factors."""
        if not self.pipeline:
            self.load()

        cleaned = clean_text(text)
        if not cleaned:
            return {
                "category": "benign",
                "scam_type": "benign",
                "risk_score": 5.0,
                "risk_verdict": "BENIGN",
                "confidence": 0.90,
                "class_probabilities": {"benign": 0.90},
                "explainability_factors": [],
                "recommended_actions": CATEGORY_ACTIONS["benign"],
            }

        probs = self.pipeline.predict_proba([cleaned])[0]
        class_probs = {cls_name: round(float(p), 4) for cls_name, p in zip(self.classes_, probs)}

        # Find top predicted class
        top_idx = int(np.argmax(probs))
        predicted_class = self.classes_[top_idx]
        confidence = float(probs[top_idx])

        # Base severity score
        base_severity = CATEGORY_SEVERITY.get(predicted_class, 0.50)
        risk_score = round(base_severity * 100.0 * (0.6 + 0.4 * confidence), 1)
        risk_score = min(99.0, max(5.0, risk_score))

        if risk_score >= 80:
            verdict = "CRITICAL_THREAT"
        elif risk_score >= 60:
            verdict = "LIKELY_SCAM"
        elif risk_score >= 35:
            verdict = "SUSPICIOUS"
        else:
            verdict = "BENIGN"

        # Generate explainability factors
        factors: List[Dict[str, str]] = []
        if predicted_class != "benign":
            factors.append({
                "factor": f"Pattern Match: {predicted_class.replace('_', ' ').title()}",
                "impact": "HIGH" if risk_score >= 75 else "MEDIUM",
                "description": f"ML model detected lexical markers characteristic of known {predicted_class.replace('_', ' ')} fraud patterns (confidence: {int(confidence * 100)}%).",
            })

            # Check specific token triggers
            lower_text = text.lower()
            if "disconnect" in lower_text or "bijli" in lower_text or "power cut" in lower_text:
                factors.append({
                    "factor": "Disconnection Threat & Urgency",
                    "impact": "CRITICAL",
                    "description": "Message threatens immediate utility termination to provoke panicked compliance.",
                })
            if "telegram" in lower_text or "like" in lower_text or "part-time" in lower_text:
                factors.append({
                    "factor": "Prepaid Task Funnel",
                    "impact": "HIGH",
                    "description": "Directs user to messaging channels for advance fee / crypto tasks.",
                })
            if "qr" in lower_text or "upi pin" in lower_text or "scan" in lower_text:
                factors.append({
                    "factor": "Reverse Payment Trap",
                    "impact": "CRITICAL",
                    "description": "Requests user to scan QR or enter PIN, which debits money rather than crediting.",
                })
            if "cbi" in lower_text or "police" in lower_text or "arrest" in lower_text or "narcotics" in lower_text:
                factors.append({
                    "factor": "Digital Arrest Extortion",
                    "impact": "CRITICAL",
                    "description": "Impersonates law enforcement demanding video interrogation and escrow payments.",
                })

        actions = CATEGORY_ACTIONS.get(predicted_class, CATEGORY_ACTIONS["other"])

        return {
            "category": predicted_class,
            "scam_type": predicted_class,
            "risk_score": risk_score,
            "risk_verdict": verdict,
            "confidence": round(confidence, 4),
            "class_probabilities": class_probs,
            "explainability_factors": factors,
            "recommended_actions": actions,
        }


# Singleton classifier instance
_classifier_instance: Optional[ScamMessageClassifier] = None


def get_classifier() -> ScamMessageClassifier:
    """Retrieve initialized ScamMessageClassifier singleton."""
    global _classifier_instance
    if _classifier_instance is None:
        _classifier_instance = ScamMessageClassifier()
        _classifier_instance.load()
    return _classifier_instance


def train_uci_binary_benchmark(retrain: bool = False) -> Dict[str, Any]:
    """Train and independently evaluate binary spam/smishing classifier on UCI SMS Spam Collection.
    
    Uses strict deduplication, 70/15/15 stratified train/validation/test split,
    and keeps synthetic Indian-context data completely separated.
    """
    if not retrain and UCI_METADATA_PATH.exists() and UCI_MODEL_PATH.exists():
        with open(UCI_METADATA_PATH, "r", encoding="utf-8") as f:
            return json.load(f)

    if not UCI_DATASET_PATH.exists():
        return {
            "status": "DATASET_MISSING",
            "error": f"UCI dataset not found at {UCI_DATASET_PATH}",
        }

    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    seen_fps = set()
    texts: List[str] = []
    labels: List[int] = []  # 1 = spam/smishing, 0 = ham/legitimate
    raw_count = 0

    for line in UCI_DATASET_PATH.read_text(encoding="utf-8", errors="ignore").splitlines():
        if "\t" not in line:
            continue
        raw_count += 1
        lbl_str, msg = line.split("\t", 1)
        fp = _normalize_text_fingerprint(msg)
        if not fp or fp in seen_fps:
            continue
        seen_fps.add(fp)
        texts.append(clean_text(msg))
        labels.append(1 if lbl_str.strip().lower() == "spam" else 0)

    # Stratified 70% train / 15% validation / 15% independent held-out test
    x_train, x_temp, y_train, y_temp = train_test_split(
        texts, labels, test_size=0.30, stratify=labels, random_state=42
    )
    x_val, x_test, y_val, y_test = train_test_split(
        x_temp, y_temp, test_size=0.50, stratify=y_temp, random_state=42
    )

    pipe = Pipeline([
        ("tfidf", TfidfVectorizer(ngram_range=(1, 2), max_features=8000, sublinear_tf=True, min_df=2)),
        ("clf", LogisticRegression(C=3.0, max_iter=1000, class_weight="balanced", random_state=42)),
    ])
    pipe.fit(x_train, y_train)

    # Validation split metrics
    val_preds = pipe.predict(x_val)
    val_acc = float(accuracy_score(y_val, val_preds))

    # Independent held-out test set evaluation (measured once, zero tuning leakage)
    t0 = time.perf_counter()
    test_preds = pipe.predict(x_test)
    test_probs = pipe.predict_proba(x_test)[:, 1]
    avg_latency_ms = ((time.perf_counter() - t0) * 1000.0) / max(1, len(x_test))

    prec, rec, f1, _ = precision_recall_fscore_support(y_test, test_preds, average="binary", zero_division=0)
    acc = float(accuracy_score(y_test, test_preds))
    roc_auc = float(roc_auc_score(y_test, test_probs))
    pr_auc = float(average_precision_score(y_test, test_probs))
    cm = confusion_matrix(y_test, test_preds, labels=[0, 1]).tolist()
    tn, fp, fn, tp = cm[0][0], cm[0][1], cm[1][0], cm[1][1]

    meta = {
        "model_version": "ScamAlert-UCI-Binary-v1.0",
        "dataset": "UCI SMS Spam Collection (Almeida & Hidalgo, CC BY 4.0)",
        "trained_at": datetime.now(timezone.utc).isoformat(),
        "raw_samples": raw_count,
        "deduplicated_samples": len(texts),
        "duplicates_removed": raw_count - len(texts),
        "train_samples": len(x_train),
        "validation_samples": len(x_val),
        "test_samples": len(x_test),
        "spam_ratio": round(sum(labels) / max(1, len(labels)), 4),
        "validation_accuracy": round(val_acc, 4),
        "test_accuracy": round(acc, 4),
        "precision": round(float(prec), 4),
        "recall": round(float(rec), 4),
        "f1_score": round(float(f1), 4),
        "roc_auc": round(roc_auc, 4),
        "pr_auc": round(pr_auc, 4),
        "confusion_matrix": cm,
        "true_negatives": int(tn),
        "false_positives": int(fp),
        "false_negatives": int(fn),
        "true_positives": int(tp),
        "avg_inference_latency_ms": round(avg_latency_ms, 4),
    }

    joblib.dump(pipe, UCI_MODEL_PATH)
    with open(UCI_METADATA_PATH, "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)

    return meta


def get_ml_evaluation_summary() -> Dict[str, Any]:
    """Return full, transparent ML evaluation reports for both Indian typology & UCI public benchmark."""
    clf = get_classifier()
    uci_meta = train_uci_binary_benchmark(retrain=False)
    return {
        "multiclass_indian_typology": clf.metadata,
        "public_uci_binary_benchmark": uci_meta,
        "transparency_note": (
            "Model probability scores measure lexical pattern match against historical training corpora, "
            "NOT proof of criminal intent or human fraud probability."
        ),
    }
