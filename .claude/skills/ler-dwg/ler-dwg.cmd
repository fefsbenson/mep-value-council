@echo off
set AQUI=%~dp0
set PY=%MVC_PYTHON%
if "%PY%"=="" set PY=%AQUI%..\..\..\.venv\Scripts\python.exe
if not exist "%PY%" set PY=python
"%PY%" "%AQUI%scripts\dwg_ler.py" %*
