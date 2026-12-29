@echo off
setlocal
title Brickville Studio 3D
cd /d "%~dp0"
echo.
echo   BRICKVILLE STUDIO 3D
echo   Modo seguro: R$ 0,00 gastos. ElevenLabs e Higgsfield bloqueados.
echo.

rem 1. Python: prefere o 3.12, aceita outro 3.11 ou mais novo
set "PY="
py -3.12 -c "import sys" >nul 2>&1 && set "PY=py -3.12"
if not defined PY py -3 -c "import sys; sys.exit(sys.version_info < (3, 11))" >nul 2>&1 && set "PY=py -3"
if not defined PY python -c "import sys; sys.exit(sys.version_info < (3, 11))" >nul 2>&1 && set "PY=python"
if not defined PY goto :sem_python

rem 2. Pacotes: so na primeira vez (precisa de internet uma unica vez)
if exist ".venv\pronto.txt" goto :abrir
echo   Primeira vez: preparando o estudio. Isso acontece uma vez so.
if not exist ".venv\Scripts\python.exe" %PY% -m venv .venv
if errorlevel 1 goto :falhou
".venv\Scripts\python.exe" -m pip install --disable-pip-version-check -q -r requirements.txt
if errorlevel 1 goto :falhou
echo ok> ".venv\pronto.txt"

:abrir
if /i "%~1"=="dev" goto :dev
echo   Abrindo no navegador: http://127.0.0.1:8765
echo   Para desligar, feche esta janela.
echo.
".venv\Scripts\python.exe" backend\main.py 8765 --abrir
if errorlevel 1 goto :falhou
exit /b 0

rem Modo de programacao: INICIAR_ESTUDIO_BRICKVILLE.bat dev  (precisa do Node.js)
:dev
where npm >nul 2>&1
if errorlevel 1 goto :sem_node
start "Brickville - servidor" ".venv\Scripts\python.exe" backend\main.py 8765
cd frontend
if not exist node_modules call npm ci
call npx vite --open
exit /b 0

:sem_node
echo   O modo dev precisa do Node.js 20 ou mais novo. Sem ele, abra o arquivo sem o "dev".
pause
exit /b 1
:sem_python
echo   Nao achei o Python. Instale o Python 3.12 em python.org e marque "Add python.exe to PATH".
pause
exit /b 1
:falhou
echo.
echo   O estudio nao abriu. A mensagem de erro esta logo acima.
echo   Se foi na primeira vez, confira a internet e abra este arquivo de novo.
pause
exit /b 1
