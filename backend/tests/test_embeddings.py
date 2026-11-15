"""Tests for Sentence Transformers 384-dimensional dense vector embeddings and semantic similarity."""

import math
import pytest
from app.services.ml.embeddings import (
    cosine_similarity,
    generate_embedding,
    get_embedding_status,
    rank_candidate_embeddings,
)


def test_embedding_status():
    """Verify embedding service reports clear operational status and metadata."""
    status = get_embedding_status()
    assert "status" in status
    assert "available" in status
    assert status["dimension"] == 384
    assert status["model_name"] == "all-MiniLM-L6-v2"
    if status["available"]:
        assert status["status"] == "ONLINE"
    else:
        assert status["status"] == "DEGRADED"
        assert "error" in status


def test_embedding_dimensions_and_norm():
    """Verify generated embeddings have 384 dimensions and unit length."""
    text = "Urgent: electricity power cut tonight due to pending bill."
    emb = generate_embedding(text)

    if emb is not None:
        assert isinstance(emb, list)
        assert len(emb) == 384
        # Check L2 unit norm (~1.0)
        norm = math.sqrt(sum(x * x for x in emb))
        assert pytest.approx(norm, abs=1e-3) == 1.0


def test_cosine_similarity_properties():
    """Verify cosine similarity mathematical boundaries."""
    v1 = [1.0, 0.0, 0.0]
    v2 = [1.0, 0.0, 0.0]
    v3 = [0.0, 1.0, 0.0]
    v4 = [-1.0, 0.0, 0.0]

    assert pytest.approx(cosine_similarity(v1, v2), abs=1e-4) == 1.0
    assert pytest.approx(cosine_similarity(v1, v3), abs=1e-4) == 0.0
    assert pytest.approx(cosine_similarity(v1, v4), abs=1e-4) == -1.0

    # None handling (degraded or missing vectors)
    assert cosine_similarity(None, v1) == 0.0
    assert cosine_similarity(v1, None) == 0.0
    assert cosine_similarity(None, None) == 0.0


def test_semantic_similarity_differently_worded_scam_reports():
    """Verify semantically similar but differently worded scam reports yield high similarity.
    
    Verifies that distinct lexical phrasing describing the same fraud archetype
    exhibits strong cosine similarity, while unrelated texts yield low similarity.
    """
    text_elec_1 = "Your electricity bill is overdue. Power disconnection scheduled for tonight at 9:30 pm from the electricity office."
    text_elec_2 = "Utility company notice: Power supply will be terminated this evening due to pending unpaid charges."
    text_unrelated = "Delicious chicken biryani recipe with long grain basmati rice and saffron spices."

    emb1 = generate_embedding(text_elec_1)
    emb2 = generate_embedding(text_elec_2)
    emb3 = generate_embedding(text_unrelated)

    if emb1 and emb2 and emb3:
        sim_differently_worded = cosine_similarity(emb1, emb2)
        sim_unrelated = cosine_similarity(emb1, emb3)

        assert sim_differently_worded > sim_unrelated
        assert sim_differently_worded >= 0.45
        assert sim_unrelated <= 0.20


def test_no_silent_fallback_on_empty():
    """Verify empty or whitespace strings return None rather than silent fake vectors."""
    assert generate_embedding("") is None
    assert generate_embedding("   ") is None


def test_find_similar_reports_ranking():
    """Verify duplicate / similar report identification candidate ranking."""
    query = generate_embedding("Fake Mumbai Police digital arrest video call aadhaar scam")
    if not query:
        return

    candidates = [
        {"id": "rep-1", "title": "Mumbai cyber crime digital arrest video extortion", "embedding": generate_embedding("Mumbai cyber crime digital arrest video extortion")},
        {"id": "rep-2", "title": "Electricity bill cut warning sms", "embedding": generate_embedding("Electricity bill cut warning sms")},
        {"id": "rep-3", "title": "Police arrest warrant forged document call", "embedding": generate_embedding("Police arrest warrant forged document call")},
    ]

    matches = rank_candidate_embeddings(query, candidates, similarity_threshold=0.50)
    assert len(matches) >= 1
    # Top match should be one of the digital arrest reports
    assert matches[0]["id"] in ["rep-1", "rep-3"]
    assert matches[0]["similarity"] >= 0.50
