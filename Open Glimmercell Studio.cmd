@echo off
setlocal
cd /d "%~dp0"
if not defined GLIMMERCELL_PORT set "GLIMMERCELL_PORT=4173"
start "Glimmercell Studio server" cmd /k node src\server.mjs
timeout /t 2 /nobreak >nul
start "" http://127.0.0.1:%GLIMMERCELL_PORT%
