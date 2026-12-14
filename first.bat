@echo off
rem Opens a prompt in backend\ with the virtualenv active and the pm command available.
set "PATH=%~dp0backend;%PATH%"
cd /d "%~dp0backend"
cmd /k ".venv\Scripts\activate.bat"
