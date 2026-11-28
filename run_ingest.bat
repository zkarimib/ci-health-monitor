@echo off
cd /d "%~dp0"
echo ---- %date% %time% >> ingest_log.txt
".venv-2\Scripts\python.exe" ingest.py >> ingest_log.txt 2>&1
