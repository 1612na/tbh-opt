@echo off
cd /d "%~dp0"

echo Iniciando TBH Bot...
echo Para parar: Ctrl+C nesta janela, ou mova o mouse para o canto superior esquerdo da tela.
echo Logs tambem sendo salvos em bot_log.txt
echo.

powershell -NoProfile -ExecutionPolicy Bypass -Command "& '.\.venv\Scripts\python.exe' -u main.py | Tee-Object -FilePath bot_log.txt"

echo.
echo Bot encerrado.
pause >nul
