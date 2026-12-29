@echo off
title VISION PC - stop
cd /d "%~dp0"
rem Zastavi VISION beziacu na pozadi (aj konzolovu, ak pocuva na 8770).
curl -s -X POST http://127.0.0.1:8770/api/shutdown >nul 2>nul
timeout /t 1 /nobreak >nul
if exist "data\vision.pid" (
  set /p VP=<"data\vision.pid"
  taskkill /PID %VP% /F >nul 2>nul
  del "data\vision.pid" >nul 2>nul
)
echo VISION PC je zastavena.
timeout /t 2 /nobreak >nul
