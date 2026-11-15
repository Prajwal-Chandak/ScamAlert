"""Tests for scikit-learn machine learning classification pipeline and Hinglish preprocessing."""

import pytest
from app.services.ml.classifier import ScamMessageClassifier
from app.services.ml.preprocessor import clean_text, normalize_hinglish


def test_hinglish_normalization():
    """Verify Hinglish phonetic colloquialisms are normalized to canonical threat terms."""
    text = "Dear sir aapka bijli bill pending hai turant bharein nahi toh bijli cut hogi."
    normalized = normalize_hinglish(text)
    assert "electricity" in normalized
    assert "immediately" in normalized


def test_clean_text_masking():
    """Verify indicators (URLs, phones, UPIs) are masked with canonical tokens."""
    raw = "Pay Rs 500 to rahul@okhdfcbank or call +91 9876543210 or visit https://scam-site.com immediately!"
    cleaned = clean_text(raw, preserve_indicators=False)

    assert "upi_token" in cleaned
    assert "phone_token" in cleaned
    assert "url_token" in cleaned


def test_classifier_train_and_metrics():
    """Verify model trains on dataset and generates valid cross-validation metrics."""
    clf = ScamMessageClassifier()
    metadata = clf.train(retrain=True)

    assert "accuracy" in metadata
    assert "f1_score" in metadata
    assert "precision" in metadata
    assert "recall" in metadata
    assert metadata["accuracy"] >= 0.80
    assert metadata["classes_count"] >= 5
    assert clf.is_trained is True


def test_classifier_predictions_and_explainability():
    """Verify model accurately predicts threat classes and returns explainability factors."""
    clf = ScamMessageClassifier()
    if not clf.is_trained:
        clf.train()

    # Electricity fraud sample
    res_elec = clf.predict("Dear consumer, your electricity bill is unpaid. Power disconnected tonight. Pay immediately at link.")
    assert res_elec["scam_type"] == "electricity_bill"
    assert res_elec["risk_score"] >= 70
    assert res_elec["confidence"] >= 0.40
    assert len(res_elec["explainability_factors"]) > 0
    assert "class_probabilities" in res_elec

    # Job scam sample
    res_job = clf.predict("Part time hotel review job. Earn daily 5000 to 8000 Rs on Telegram. No investment required.")
    assert res_job["scam_type"] in ["job_scam", "investment_ponzi"]
    assert res_job["risk_score"] >= 65

    # Benign transaction sample
    res_benign = clf.predict("Your account has been credited with Rs 500 for monthly salary from employer.")
    assert res_benign["risk_score"] < 50
    assert res_benign["scam_type"] == "benign"
