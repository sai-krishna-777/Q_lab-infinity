@echo off
rem Run Q-LAB INFINITY on http://localhost:8000
rem   start.bat         use the included frontend build (only Python is needed)
rem   start.bat build   rebuild the frontend first (needs Node.js 22.12 or newer)
rem   start.bat lan     also allow other devices on your Wi-Fi
setlocal
cd /d "%~dp0"
set "HOST=127.0.0.1"
set "BUILD="
for %%a in (%*) do (
  if /i "%%a"=="lan" set "HOST=0.0.0.0"
  if /i "%%a"=="build" set "BUILD=1"
)
if not exist frontend\dist\index.html set "BUILD=1"

set "PY="
where py >nul 2>nul && set "PY=py -3"
if not defined PY where python >nul 2>nul && set "PY=python"
if not defined PY (echo Python 3.10 or newer is required. & goto :fail)

if not defined BUILD goto :backend
where npm >nul 2>nul || (echo Node.js 22.12 or newer is required to build the frontend. & goto :fail)
cd frontend
if not exist node_modules call npm ci || goto :fail
call npm run build || goto :fail
cd ..

:backend
if not exist .venv %PY% -m venv .venv || goto :fail
call .venv\Scripts\activate.bat || goto :fail
python -m pip install -q -r backend\requirements.txt || goto :fail
cd backend
echo Open http://localhost:8000
python -m uvicorn app.main:app --host %HOST% --port 8000
goto :eof

:fail
echo Setup failed. See the messages above.
pause
exit /b 1
