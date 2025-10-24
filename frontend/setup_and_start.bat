@echo off
REM One-click setup for frontend (Windows)
REM Requires Node.js (npm) to be installed and available on PATH

cd /d %~dp0
echo Installing frontend dependencies...
npm install
n
necho Starting Next.js dev server on port 3000...
REM Opens a new window to run dev server so this script can finish
start "Next Dev" cmd /k "npm run dev"
echo Done. Visit http://localhost:3000
pause
