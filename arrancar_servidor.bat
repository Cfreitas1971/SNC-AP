@echo off
rem Arranca o servidor do SNC-AP Report e abre a aplicacao no navegador.
rem Fechar esta janela (ou Ctrl+C) tambem para o servidor; em alternativa, usar parar_servidor.bat.
setlocal
title SNC-AP Report - servidor
pushd "%~dp0"

rem Python: primeiro o ambiente deste PC (%LOCALAPPDATA%), depois o .venv da pasta do projeto.
set "PY=%LOCALAPPDATA%\SNC-AP_Report\venv\Scripts\python.exe"
if not exist "%PY%" set "PY=%~dp0.venv\Scripts\python.exe"
if not exist "%PY%" (
  echo Nao encontrei o Python da aplicacao.
  echo Crie o ambiente deste PC, como explica o CLAUDE.md, seccao "Posto de trabalho".
  goto :fim_erro
)

rem Anfitriao e porta vem da configuracao (variaveis SNCAP_* ou .env).
set "ANFITRIAO="
set "PORTA="
set "CFG=%TEMP%\sncap_config_%RANDOM%.txt"
"%PY%" -c "from app.core.config import carregar_config as f; c = f(); print(c.anfitriao); print(c.porta)" > "%CFG%"
<"%CFG%" (
  set /p "ANFITRIAO="
  set /p "PORTA="
)
del "%CFG%" >nul 2>&1
if not defined PORTA (
  echo Nao consegui ler a configuracao. Veja a mensagem acima.
  goto :fim_erro
)
set "URL=http://%ANFITRIAO%:%PORTA%/"

rem Se a porta ja estiver ocupada, nao arranca outro.
powershell -NoProfile -Command "if (Get-NetTCPConnection -LocalPort %PORTA% -State Listen -ErrorAction SilentlyContinue) { exit 1 }"
if errorlevel 1 (
  echo A porta %PORTA% ja esta ocupada: o servidor ja deve estar a correr.
  echo Abra %URL% ou use parar_servidor.bat.
  start "" "%URL%"
  goto :fim_erro
)

rem Abre o navegador quando o servidor responder (espera ate 60 s).
start "" /min powershell -NoProfile -WindowStyle Hidden -Command "for ($i = 0; $i -lt 60; $i++) { try { Invoke-WebRequest -UseBasicParsing '%URL%' -TimeoutSec 2 | Out-Null; Start-Process '%URL%'; break } catch { Start-Sleep -Seconds 1 } }"

echo Servidor em %URL%  (modo de envio da configuracao: simulado por omissao)
echo Para parar: feche esta janela, Ctrl+C, ou parar_servidor.bat.
echo.
"%PY%" arrancar.py
popd
exit /b 0

:fim_erro
popd
pause
exit /b 1
