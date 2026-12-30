@echo off
chcp 65001 >nul
setlocal
title Ponto Eletrônico - Servidor
cd /d "%~dp0"

set "TASK=PontoEletronico"
set "FWRULE=Ponto Eletronico (TCP 3000)"
set "PORTA=3000"

REM Modo interno: executado pelo agendador de tarefas (serviço)
if /i "%~1"=="servico-exec" goto :servico_exec

REM Ações diretas: iniciar.bat [console|instalar|remover|iniciar|parar|status]
if /i "%~1"=="console"  goto :console
if /i "%~1"=="instalar" goto :instalar
if /i "%~1"=="remover"  goto :remover
if /i "%~1"=="iniciar"  goto :iniciar
if /i "%~1"=="parar"    goto :parar
if /i "%~1"=="status"   goto :status

:menu
cls
echo.
echo ╔═══════════════════════════════════════════════════╗
echo ║          🕐 Ponto Eletrônico - Servidor           ║
echo ║    Sistema de Controle de Entrada e Saída         ║
echo ╚═══════════════════════════════════════════════════╝
echo.
echo   [1] Executar agora neste console
echo   [2] Instalar como serviço (inicia com o Windows)
echo   [3] Remover serviço
echo   [4] Iniciar serviço
echo   [5] Parar serviço
echo   [6] Status do serviço
echo   [0] Sair
echo.
choice /c 1234560 /n /m "Escolha uma opção: "
set "OPC=%errorlevel%"
if "%OPC%"=="1" goto :console
if "%OPC%"=="2" goto :instalar
if "%OPC%"=="3" goto :remover
if "%OPC%"=="4" goto :iniciar
if "%OPC%"=="5" goto :parar
if "%OPC%"=="6" goto :status
exit /b 0

:console
call :verificar_python || goto :fim
echo.
echo ✅ Iniciando servidor...
echo.
"%PY%" server.py
goto :fim

:instalar
call :exigir_admin instalar %~2 || goto :fim
call :verificar_python || goto :fim
set "MODO=%~2"
if /i "%MODO%"=="boot" goto :instalar_go
if /i "%MODO%"=="logon" goto :instalar_go
echo.
echo   Quando o servidor deve iniciar?
echo   [L] Ao fazer logon no Windows ^(recomendado; necessario se a pasta estiver no Google Drive^)
echo   [B] Ao ligar o computador, mesmo sem ninguem logado ^(pasta em disco local, ex.: C:\PontoEletronico^)
choice /c LB /n /m "Escolha [L/B]: "
if errorlevel 2 (set "MODO=boot") else (set "MODO=logon")
:instalar_go
echo.
echo Instalando serviço "%TASK%" (modo: %MODO%)...
if /i "%MODO%"=="boot" goto :instalar_boot
del "%~dp0python_path.txt" >nul 2>&1
schtasks /Create /TN "%TASK%" /TR "\"%~f0\" servico-exec" /SC ONLOGON /RL HIGHEST /F >nul
goto :instalar_check
:instalar_boot
REM Como SYSTEM o PATH do usuário não existe: grava o caminho completo do Python
>"%~dp0python_path.txt" echo %PY%
schtasks /Create /TN "%TASK%" /TR "\"%~f0\" servico-exec" /SC ONSTART /RU SYSTEM /RL HIGHEST /F >nul
:instalar_check
if errorlevel 1 (
    echo ❌ Falha ao criar a tarefa agendada.
    goto :fim
)
REM Sem limite de tempo de execução e sem restrição de bateria
powershell -NoProfile -Command "$s=New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -ExecutionTimeLimit ([TimeSpan]::Zero) -StartWhenAvailable; Set-ScheduledTask -TaskName '%TASK%' -Settings $s | Out-Null"
netsh advfirewall firewall delete rule name="%FWRULE%" >nul 2>&1
netsh advfirewall firewall add rule name="%FWRULE%" dir=in action=allow protocol=TCP localport=%PORTA% >nul
schtasks /Run /TN "%TASK%" >nul
echo ✅ Serviço instalado e iniciado. Ele iniciará sozinho após reiniciar o Windows.
echo    Acesso: http://localhost:%PORTA%
echo    Log:    %~dp0logs\server.log
goto :fim

:remover
call :exigir_admin remover || goto :fim
schtasks /End /TN "%TASK%" >nul 2>&1
del "%~dp0python_path.txt" >nul 2>&1
schtasks /Delete /TN "%TASK%" /F >nul 2>&1
if errorlevel 1 (
    echo ❌ Serviço não encontrado.
) else (
    echo ✅ Serviço removido.
)
netsh advfirewall firewall delete rule name="%FWRULE%" >nul 2>&1
goto :fim

:iniciar
schtasks /Run /TN "%TASK%" >nul 2>&1
if errorlevel 1 (echo ❌ Serviço não instalado ou sem permissão.) else (echo ✅ Serviço iniciado.)
goto :fim

:parar
schtasks /End /TN "%TASK%" >nul 2>&1
if errorlevel 1 (echo ❌ Serviço não instalado, parado ou sem permissão.) else (echo ✅ Serviço parado.)
goto :fim

:status
schtasks /Query /TN "%TASK%" /FO LIST 2>nul | findstr /i "Tarefa TaskName Status"
if errorlevel 1 echo Serviço não instalado.
goto :fim

:servico_exec
REM Mantém o servidor ativo: reinicia automaticamente se o processo encerrar
if not exist logs mkdir logs
set "PYTHONUTF8=1"
set "PYTHONIOENCODING=utf-8"
set "PY=python"
if exist "%~dp0python_path.txt" set /p PY=<"%~dp0python_path.txt"
:loop
echo [%date% %time%] Iniciando server.py>>logs\server.log
"%PY%" server.py >>logs\server.log 2>&1
echo [%date% %time%] Servidor encerrado, reiniciando em 5s>>logs\server.log
timeout /t 5 /nobreak >nul
goto :loop

:verificar_python
set "PY="
python --version >nul 2>&1
if not errorlevel 1 for /f "delims=" %%P in ('python -c "import sys;print(sys.executable)"') do set "PY=%%P"
if not defined PY (
    py -3 --version >nul 2>&1
    if not errorlevel 1 for /f "delims=" %%P in ('py -3 -c "import sys;print(sys.executable)"') do set "PY=%%P"
)
if not defined PY (
    echo.
    echo ❌ Erro: Python não encontrado!
    echo.
    echo Baixe Python em: https://www.python.org/downloads/
    echo.
    exit /b 1
)
exit /b 0

:exigir_admin
net session >nul 2>&1
if not errorlevel 1 exit /b 0
echo Solicitando permissão de administrador...
powershell -NoProfile -Command "Start-Process -FilePath '%~f0' -ArgumentList '%~1 %~2' -Verb RunAs"
exit /b 1

:fim
echo.
pause
endlocal
