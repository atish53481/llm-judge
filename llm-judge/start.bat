@echo off
REM One-click launcher for LLM Judge.
REM Double-click this file in Explorer to start Mock LLM, Backend, and Frontend.
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0start.ps1" %*
pause
