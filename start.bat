@echo off
cd /d "%~dp0"
py -m pip install mpremote pyserial
if errorlevel 1 goto end
if not defined OPENAI_API_KEY (
  echo Enter your NEW OpenAI API key when prompted.
  for /f "usebackq delims=" %%K in (`powershell -NoProfile -Command "$s=Read-Host 'API key' -AsSecureString; [System.Net.NetworkCredential]::new('', $s).Password"`) do set "OPENAI_API_KEY=%%K"
)
start "" http://127.0.0.1:8765
py server.py
:end
pause
