@echo off
rem Starts backend + frontend and opens the website. Ollama must be running.
start "Backend" /d "%~dp0backend" cmd /k ".venv\Scripts\python.exe -m uvicorn app.main:app"
start "Frontend" /d "%~dp0frontend" cmd /k "npm run dev"
timeout /t 10 >nul
start http://localhost:5173
