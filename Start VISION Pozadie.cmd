@echo off
title VISION PC - pozadie
cd /d "%~dp0"
rem VISION na pozadi: ziadne cierne okno, server bezi dalej aj po
rem zatvoreni okna programu. Zastavis ho cez "Stop VISION.cmd".
set "PYW="
where pyw >nul 2>nul && set "PYW=pyw -3"
if not defined PYW ( where pythonw >nul 2>nul && set "PYW=pythonw" )
if not defined PYW (
  echo Nenasiel sa pythonw (Python 3 bez konzoly).
  echo Nainstaluj Python 3 z https://www.python.org/downloads/
  echo a zaskrtni "Add python.exe to PATH", potom spusti znova.
  pause
  goto :end
)
start "" /b %PYW% vision_pc.py --background
echo VISION PC bezi na pozadi. Okno programu sa otvori samo.
echo Toto okno mozes zatvorit - VISION pobezi dalej.
timeout /t 3 /nobreak >nul
:end
