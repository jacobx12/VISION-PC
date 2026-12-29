@echo off
title VISION PC - otvor okno
cd /d "%~dp0"
rem Ak VISION uz bezi (aj na pozadi), len otvori jej okno programu.
rem Ak nebezi, spusti ju normalne v tomto okne.
set "PY="
where py >nul 2>nul && set "PY=py -3"
if not defined PY ( where python >nul 2>nul && set "PY=python" )
if not defined PY (
  echo Python 3 sa na tomto PC nenasiel.
  echo Nainstaluj ho z https://www.python.org/downloads/
  pause
  goto :end
)
%PY% vision_pc.py
:end
