@echo off
title ScamAlert Local Launcher
echo ======================================================
echo   ScamAlert - Starting Backend (8001) + Web (5174)
echo ======================================================
echo.

start "ScamAlert Backend (8001)" cmd /k "cd /d %~dp0backend && python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8001"
start "ScamAlert Web (5174)" cmd /k "cd /d %~dp0web && set VITE_API_BASE_URL=http://127.0.0.1:8001/api/v1 && npm.cmd run dev -- --port 5174"

echo Waiting 4 seconds before opening http://localhost:5174 ...
timeout /t 4 /nobreak > nul
start "" "http://localhost:5174"
