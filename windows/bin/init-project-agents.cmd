@echo off
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0init-project-agents.ps1" %*
