@echo off
REM Double-click to start the SkillPulse AI app. Close this window to stop it.
cd /d "%~dp0app"
py -3.12 -m streamlit run streamlit_app.py
pause
