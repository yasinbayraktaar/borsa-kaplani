@echo off
chcp 65001 >nul
cd /d "%~dp0"
set PORT=8765
where py >nul 2>nul && (set PY=py) || (set PY=python)
echo Borsa Kaplani baslatiliyor: http://localhost:%PORT%
echo Kapatmak icin bu pencereyi kapat.
start "" "http://localhost:%PORT%"
%PY% -m http.server %PORT%
pause
