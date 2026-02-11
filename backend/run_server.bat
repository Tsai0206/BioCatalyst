@echo off
echo Starting Project Catalyst Backend...
echo Access API docs at: http://localhost:8000/docs

python -m uvicorn app.main:app --reload --port 8000
pause
