@echo off
REM Script para iniciar o Servidor Ponto Eletrônico
REM Compatível com Python 3.12 instalado

echo.
echo ╔════════════════════════════════════════════════════════════╗
echo ║      🕐 Ponto Eletrônico - Iniciando Servidor...         ║
echo ╚════════════════════════════════════════════════════════════╝
echo.

REM Definir variáveis
set PYTHON_PATH=C:\Program Files\Python312\python.exe
set PROJECT_DIR=%~dp0
set PORT=3000

REM Verificar se Python existe
if not exist "%PYTHON_PATH%" (
    echo ❌ ERRO: Python não encontrado em %PYTHON_PATH%
    echo.
    echo Instale Python 3.12+ em: https://www.python.org/downloads/
    pause
    exit /b 1
)

REM Verificar se server.py existe
if not exist "%PROJECT_DIR%server.py" (
    echo ❌ ERRO: server.py não encontrado em %PROJECT_DIR%
    pause
    exit /b 1
)

REM Iniciar servidor
echo ✅ Iniciando servidor com Python 3.12...
echo.
echo 📍 Localização: %PROJECT_DIR%
echo 🔌 Porta: %PORT%
echo.
echo ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
echo.

cd /d "%PROJECT_DIR%"
"%PYTHON_PATH%" server.py

REM Se chegou aqui, o servidor foi encerrado
echo.
echo ⚠️  Servidor encerrado
pause
