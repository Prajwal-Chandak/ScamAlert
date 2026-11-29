"""Security hygiene and ML/API performance verification script (Stage 8)."""

import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BACKEND_DIR = ROOT / "backend"
sys.path.insert(0, str(BACKEND_DIR))


def check_secret_hygiene() -> dict:
    gitignore = (ROOT / ".gitignore").read_text(encoding="utf-8")
    required_ignores = [".env", "firebase-key.json", "*.jks", "*.keystore"]
    missing = [item for item in required_ignores if item not in gitignore]

    # Check tracked-looking credential filenames not inside .env.example
    sensitive_files = []
    for pattern in [".env", "firebase-key.json", "*firebase-adminsdk*.json"]:
        for f in ROOT.rglob(pattern):
            if ".git" in f.parts or "node_modules" in f.parts:
                continue
            sensitive_files.append(str(f.relative_to(ROOT)))

    return {
        "gitignore_missing_patterns": missing,
        "local_secret_files_present": sensitive_files,
        "env_example_exists": (BACKEND_DIR / ".env.example").exists(),
        "status": "PASS" if not missing else "WARN",
    }


def benchmark_ml_and_embeddings() -> dict:
    from app.services.ml.classifier import get_classifier, get_ml_evaluation_summary
    from app.services.ml.embeddings import generate_embedding

    sample_text = (
        "URGENT: Your SBI YONO account will be blocked today. "
        "Update KYC via http://sbi-kyc-verify-now.top immediately."
    )

    clf = get_classifier()
    # Warm once, then benchmark 20 iterations
    clf.predict(sample_text)
    t0 = time.perf_counter()
    for _ in range(20):
        pred = clf.predict(sample_text)
    clf_ms = ((time.perf_counter() - t0) / 20.0) * 1000.0

    # Benchmark embedding latency (first call loads model if not warmed)
    t_load0 = time.perf_counter()
    vec = generate_embedding(sample_text)
    embed_cold_ms = (time.perf_counter() - t_load0) * 1000.0

    t_warm0 = time.perf_counter()
    for _ in range(10):
        generate_embedding(sample_text)
    embed_warm_ms = ((time.perf_counter() - t_warm0) / 10.0) * 1000.0

    return {
        "classifier_top_prediction": pred.get("predicted_category"),
        "classifier_avg_ms": round(clf_ms, 3),
        "embedding_dim": len(vec) if vec else 0,
        "embedding_cold_ms": round(embed_cold_ms, 1),
        "embedding_warm_avg_ms": round(embed_warm_ms, 2),
        "evaluation_artifacts": get_ml_evaluation_summary(),
    }


if __name__ == "__main__":
    report = {
        "security_hygiene": check_secret_hygiene(),
        "performance_benchmark": benchmark_ml_and_embeddings(),
    }
    print(json.dumps(report, indent=2))
