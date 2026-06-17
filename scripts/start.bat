@echo off
echo Starting EV Charger Dashboard Server...
echo Open http://localhost:8080 in your browser
cd /d "%~dp0\.."
python src\server\server.py
pause
