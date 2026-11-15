"""ScamAlert Environment and Prerequisite Verification Script.

Checks installed Python version, directory structure, environment configuration files,
and prints actionable setup status for Stage 0.
"""

import sys
import os
from pathlib import Path


def check_status():
    print("=" * 70)
    print(" ScamAlert – Environment Verification & Foundation Check")
    print("=" * 70)

    # 1. Check Python version
    py_ver = sys.version_info
    print(f"\n[1] Python Runtime: {py_ver.major}.{py_ver.minor}.{py_ver.micro}")
    if py_ver.major >= 3 and py_ver.minor >= 11:
        print("    --> PASS: Python version meets requirement (>= 3.11)")
    else:
        print("    --> WARNING: Python 3.11+ is strongly recommended")

    # 2. Check Directory Structure
    root = Path(__file__).resolve().parent.parent
    print(f"\n[2] Checking Workspace Directory Structure at: {root}")

    required_dirs = [
        "docs/architecture",
        "docs/roadmap",
        "docs/setup",
        "backend/app/core",
        "backend/app/models",
        "backend/app/schemas",
        "backend/app/api/v1/endpoints",
        "backend/app/services/external_apis",
        "backend/app/utils",
        "backend/alembic/versions",
        "backend/tests/unit",
        "backend/tests/integration",
        "ml/pipelines",
        "ml/models",
        "web/src/components",
        "web/src/pages",
        "mobile/lib/core",
        "mobile/lib/data",
        "mobile/lib/presentation",
        "infra/postgres",
        "scripts",
    ]

    all_dirs_exist = True
    for d in required_dirs:
        dir_path = root / d
        if not dir_path.is_dir():
            print(f"    --> MISSING: {d}")
            all_dirs_exist = False

    if all_dirs_exist:
        print(f"    --> PASS: All {len(required_dirs)} required architecture directories exist.")

    # 3. Check Core Documents
    required_docs = [
        "docs/architecture/technical_architecture.md",
        "docs/architecture/database_design.md",
        "docs/architecture/api_specification.md",
        "docs/architecture/ml_architecture.md",
        "docs/roadmap/development_roadmap.md",
        "docs/setup/prerequisites.md",
        "docs/setup/local_development_guide.md",
        ".env.example",
        "backend/.env.example",
        "web/.env.example",
        "infra/docker-compose.yml",
        "infra/postgres/init.sql",
        "backend/requirements.txt",
        "backend/app/core/config.py",
        "backend/app/main.py",
        "web/package.json",
        "mobile/pubspec.yaml",
    ]

    print("\n[3] Checking Foundation Specifications & Configs:")
    all_docs_exist = True
    for f in required_docs:
        doc_path = root / f
        if not doc_path.is_file():
            print(f"    --> MISSING: {f}")
            all_docs_exist = False
        else:
            size_kb = doc_path.stat().st_size / 1024
            print(f"    --> OK: {f:<45} ({size_kb:6.1f} KB)")

    print("\n" + "=" * 70)
    if all_dirs_exist and all_docs_exist:
        print(" CONCLUSION: Stage 0 Technical Foundation is 100% Complete & Verified!")
        print(" You are ready to proceed to Stage 1 (Backend Core & JWT RBAC Auth).")
    else:
        print(" CONCLUSION: Some components are missing. Please inspect the log above.")
    print("=" * 70)


if __name__ == "__main__":
    check_status()
