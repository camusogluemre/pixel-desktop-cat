@echo off
cd /d "%~dp0"
where py >nul 2>nul && (py desktop_cat.py) || (python desktop_cat.py)
pause
