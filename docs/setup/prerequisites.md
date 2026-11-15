# ScamAlert: System Prerequisites & Tooling Guide

**Target Audience:** Developers, Engineers, and Contributors  
**Supported Platforms:** Windows 10/11, macOS (Apple Silicon / Intel), Linux (Ubuntu 22.04 LTS / Debian 12)  

---

## 1. System Requirements & Baseline Tooling

To develop and test all components of the ScamAlert monorepo (Backend, Web, Mobile, ML, Database), your workstation requires the following core runtimes:

| Component | Minimum Version | Recommended Version | Verification Command | Notes |
| :--- | :--- | :--- | :--- | :--- |
| **Python** | 3.11.0 | 3.11 or 3.12 | `python --version` | Required for FastAPI backend and ML pipelines |
| **Node.js** | 18.18.0 LTS | 20.x or 22.x LTS | `node --version` | Required for React/Vite web application |
| **npm** | 9.x | 10.x+ | `npm.cmd --version` (Win) | Package manager for Web application |
| **PostgreSQL** | 15.0 | 16.x | `psql --version` | Primary transactional database |
| **pgvector** | 0.5.0 | 0.7.0+ | `psql -c "SELECT * FROM pg_available_extensions WHERE name = 'vector';"` | Vector extension for dense embeddings |
| **Docker** | 24.0+ | Docker Desktop 4.25+ | `docker --version` | Recommended for running PostgreSQL + pgvector + Redis with zero friction |
| **Flutter SDK** | 3.19.0 | 3.24+ | `flutter --version` | Required for Android/iOS mobile application |
| **Git** | 2.30+ | Latest | `git --version` | Version control |

---

## 2. Platform-Specific Setup Guides

### 2.1 Windows 11 / Windows 10 (Current Environment)

#### 1. Python 3.11+ Installation
- Ensure Python is added to the system PATH.
- If multiple Python versions are present, use the Python launcher: `py -3.11` or create a dedicated virtual environment:
  ```powershell
  python -m venv venv
  .\venv\Scripts\Activate.ps1
  ```
- *PowerShell Execution Policy:* If PowerShell prevents activating virtual environments or running npm scripts, run:
  ```powershell
  Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
  ```

#### 2. Node.js & npm Installation
- Node.js LTS is installed. On Windows PowerShell, if `npm` command fails due to execution policy, use `npm.cmd` or ensure `Set-ExecutionPolicy RemoteSigned` has been executed.

#### 3. PostgreSQL 16 with pgvector (Two Options)

##### Option A: Docker (Recommended)
Docker Desktop provides a 1-click PostgreSQL with `pgvector` pre-installed:
```powershell
docker compose -f infra/docker-compose.yml up -d db redis
```

##### Option B: Native Windows PostgreSQL 16 + pgvector
1. Install PostgreSQL 16 using EnterpriseDB Windows Installer.
2. Download the precompiled Windows binaries for `pgvector` from [pgvector GitHub releases](https://github.com/pgvector/pgvector/releases).
3. Copy `vector.dll` into `C:\Program Files\PostgreSQL\16\lib` and copy `vector.control` and `vector--*.sql` into `C:\Program Files\PostgreSQL\16\share\extension`.
4. Open pgAdmin or `psql` and enable:
   ```sql
   CREATE EXTENSION vector;
   ```

#### 4. Flutter SDK Setup (For Mobile Development - Stage 6)
1. Download Flutter SDK from [flutter.dev](https://flutter.dev/docs/get-started/install/windows).
2. Extract to `C:\src\flutter`.
3. Add `C:\src\flutter\bin` to your User Environment PATH.
4. Run `flutter doctor` to verify Android SDK and toolchain status.

---

## 3. External API Credentials (Optional for Stage 0-2, Required in Stage 3+)

ScamAlert can run in standalone/heuristic mode without external API keys. However, for full threat intelligence integration:
- **VirusTotal API:** Free Community API key from [virustotal.com](https://www.virustotal.com/gui/my-apikey) (4 requests/min rate limit).
- **Google Safe Browsing API:** Free Google Cloud API key with Safe Browsing API enabled.
- **Firebase Cloud Messaging:** Firebase Project Service Account JSON key from Google Cloud / Firebase Console.
