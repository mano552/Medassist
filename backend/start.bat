@echo off
echo ============================================
echo   MedAssist AI Hospital System - Backend
echo ============================================
echo.
echo Starting FastAPI server...
echo Docs available at: http://127.0.0.1:8000/docs
echo.
venv\Scripts\uvicorn.exe app.main:app --host 127.0.0.1 --port 8000 --reload
