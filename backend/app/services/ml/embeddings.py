"""Sentence Transformers dense vector embeddings and pgvector semantic matching.

Implements real sentence embeddings using all-MiniLM-L6-v2 (384 dimensions),
cosine similarity calculation, and pgvector storage and candidate retrieval.
Strictly removes silent deterministic/hash fallbacks, returning explicit
degraded-service status when model weights or hardware are unavailable.
"""

from typing import Any, Dict, List, Optional, Tuple
import numpy as np
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.report import Report

EMBEDDING_DIM = 384
MODEL_NAME = "all-MiniLM-L6-v2"

_model_instance = None
_model_error: Optional[str] = None


def _get_sentence_transformer():
    """Load SentenceTransformer model singleton or capture explicit initialization error.
    
    Uses local_files_only=True first when cached so startup avoids remote Hub latency.
    """
    global _model_instance, _model_error
    if _model_instance is None and _model_error is None:
        try:
            from sentence_transformers import SentenceTransformer
            try:
                _model_instance = SentenceTransformer(MODEL_NAME, local_files_only=True)
            except Exception:
                _model_instance = SentenceTransformer(MODEL_NAME)
            _model_error = None
        except Exception as e:
            _model_error = f"SentenceTransformer initialization failed: {str(e)}"
            _model_instance = None
            print(f"[Embeddings] DEGRADED: {_model_error}")
    return _model_instance


def get_embedding_status() -> Dict[str, Any]:
    """Return explicit operational health status of the dense embedding service."""
    model = _get_sentence_transformer()
    if model is not None:
        return {
            "status": "ONLINE",
            "available": True,
            "model_name": MODEL_NAME,
            "dimension": EMBEDDING_DIM,
            "provider": "SentenceTransformers (HuggingFace)",
            "device": str(getattr(model, "device", "cpu")),
        }
    return {
        "status": "DEGRADED",
        "available": False,
        "model_name": MODEL_NAME,
        "dimension": EMBEDDING_DIM,
        "provider": "None",
        "error": _model_error or "SentenceTransformer model is not loaded.",
    }


def generate_embedding(text: str) -> Optional[List[float]]:
    """Generate 384-dimensional dense vector embedding using SentenceTransformer.
    
    Returns:
        List[float] (384 dimensions, L2 normalized) if model is available.
        None if service is in degraded state (strictly NO silent fake vectors).
    """
    if not text or not text.strip():
        return None

    model = _get_sentence_transformer()
    if model is None:
        # Explicit degraded service - do NOT fabricate random or deterministic vectors
        return None

    try:
        emb = model.encode(text.strip(), convert_to_numpy=True, normalize_embeddings=True)
        return emb.tolist()
    except Exception as e:
        print(f"[Embeddings] Inference error: {e}")
        return None


def cosine_similarity(vec_a: Optional[List[float]], vec_b: Optional[List[float]]) -> float:
    """Compute cosine similarity between two unit vectors.
    
    Returns 0.0 if either vector is missing, degraded, or invalid.
    """
    if not vec_a or not vec_b:
        return 0.0

    a = np.array(vec_a, dtype=np.float32)
    b = np.array(vec_b, dtype=np.float32)

    norm_a = np.linalg.norm(a)
    norm_b = np.linalg.norm(b)

    if norm_a == 0.0 or norm_b == 0.0:
        return 0.0

    dot = float(np.dot(a, b) / (norm_a * norm_b))
    return float(np.clip(dot, -1.0, 1.0))


async def find_similar_reports(
    db: AsyncSession,
    query_vector: Optional[List[float]],
    similarity_threshold: float = 0.70,
    limit: int = 5,
    exclude_report_id: Optional[str] = None,
) -> List[Tuple[Report, float]]:
    """Search database for semantically similar fraud reports using genuine vector similarity."""
    if not query_vector:
        return []

    stmt = select(Report).where(Report.embedding.isnot(None))
    if exclude_report_id:
        stmt = stmt.where(Report.id != exclude_report_id)

    result = await db.execute(stmt)
    candidates = result.scalars().all()

    scored: List[Tuple[Report, float]] = []
    for rep in candidates:
        if rep.embedding:
            rep_vec = rep.embedding if isinstance(rep.embedding, list) else list(rep.embedding)
            sim = cosine_similarity(query_vector, rep_vec)
            if sim >= similarity_threshold:
                scored.append((rep, round(sim, 4)))

    scored.sort(key=lambda x: x[1], reverse=True)
    return scored[:limit]


def rank_candidate_embeddings(
    query_vector: Optional[List[float]],
    candidates: List[Dict[str, Any]],
    similarity_threshold: float = 0.50,
) -> List[Dict[str, Any]]:
    """Rank in-memory candidates by cosine similarity against a query embedding vector."""
    if not query_vector:
        return []

    scored = []
    for c in candidates:
        emb = c.get("embedding")
        if emb:
            sim = cosine_similarity(query_vector, emb)
            if sim >= similarity_threshold:
                scored.append({**c, "similarity": round(sim, 4)})
    scored.sort(key=lambda x: x["similarity"], reverse=True)
    return scored
