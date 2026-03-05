@echo off
cd /d "%~dp0"
"%USERPROFILE%\AppData\Roaming\Python\Python314\Scripts\streamlit.exe" run "%~dp0app.py" --server.headless true --browser.gatherUsageStats false
