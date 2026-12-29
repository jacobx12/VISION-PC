@echo off
title VISION PC
cd /d "%~dp0"
echo ============================================
echo   VISION PC - spustanie
echo ============================================
echo.
set "PY="
where py >nul 2>nul && set "PY=py -3"
if not defined PY ( where python >nul 2>nul && set "PY=python" )
if not defined PY (
  for /d %%D in ("%LOCALAPPDATA%\Programs\Python\Python3*") do if exist "%%D\python.exe" set "PY=%%D\python.exe"
)
if not defined PY (
  for /d %%D in ("C:\Python3*") do if exist "%%D\python.exe" set "PY=%%D\python.exe"
)
if not defined PY (
  echo Python 3 sa na tomto PC nenasiel.
  echo.
  echo Nainstaluj ho z https://www.python.org/downloads/
  echo Pri instalacii ZASKRTNI:  Add python.exe to PATH
  echo Potom spusti tento subor znova.
  echo.
  pause
  goto :end
)
echo Pouzivam: %PY%
echo Server sa spusta... prehliadac sa otvori sam.
echo Toto okno NEZATVARAJ - v nom bezi VISION.
echo Vypnutie: zatvor toto okno alebo stlac Ctrl+C.
echo.
%PY% vision_pc.py 2> vision-chyba.txt
echo.
echo ============================================
echo   VISION sa ukoncil. Ak sa zavrel sam,
echo   posli mi subor vision-chyba.txt z tohto
echo   priecinka - podla neho to opravim.
echo ============================================
pause
:end
