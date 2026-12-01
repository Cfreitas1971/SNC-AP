@echo off
rem Para o servidor do SNC-AP Report que esta a escutar na porta da configuracao.
rem So para processos que correm o arrancar.py; nao toca em mais nada.
setlocal
pushd "%~dp0"

set "PY=%LOCALAPPDATA%\SNC-AP_Report\venv\Scripts\python.exe"
if not exist "%PY%" set "PY=%~dp0.venv\Scripts\python.exe"

if exist "%PY%" (
  "%PY%" -c "from app.core.config import carregar_config as f; print(f().porta)" > "%TEMP%\sncap_porta.txt" 2>nul
  <"%TEMP%\sncap_porta.txt" set /p "PORTA="
  del "%TEMP%\sncap_porta.txt" >nul 2>&1
)
if not defined PORTA set "PORTA=8000"

powershell -NoProfile -Command ^
  "$c = Get-NetTCPConnection -LocalPort %PORTA% -State Listen -ErrorAction SilentlyContinue;" ^
  "if (-not $c) { Write-Host 'Nao ha servidor a correr na porta %PORTA%.'; exit 0 }" ^
  "foreach ($id in ($c.OwningProcess | Sort-Object -Unique)) {" ^
  "  $p = Get-CimInstance Win32_Process -Filter \"ProcessId=$id\";" ^
  "  if ($p.CommandLine -notlike '*arrancar.py*') { Write-Host \"A porta %PORTA% esta ocupada por outro programa (PID $id); nao o paro.\"; exit 1 }" ^
  "  $pai = Get-CimInstance Win32_Process -Filter \"ProcessId=$($p.ParentProcessId)\" -ErrorAction SilentlyContinue;" ^
  "  Stop-Process -Id $id -Force;" ^
  "  if ($pai -and $pai.CommandLine -like '*arrancar.py*') { Stop-Process -Id $pai.ProcessId -Force -ErrorAction SilentlyContinue }" ^
  "}" ^
  "Start-Sleep -Milliseconds 800;" ^
  "if (Get-NetTCPConnection -LocalPort %PORTA% -State Listen -ErrorAction SilentlyContinue) { Write-Host 'O servidor ainda esta a escutar.'; exit 1 }" ^
  "Write-Host 'Servidor parado; porta %PORTA% livre.'"

popd
pause
