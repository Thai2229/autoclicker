@echo off
setlocal
cd /d "%~dp0"

where py >nul 2>nul && (set PY=py -3) || (where python >nul 2>nul && (set PY=python) || (
  echo Python 3 is not installed. Get it from https://www.python.org/downloads/ and run this again.
  pause
  exit /b 1
))

echo Setting up Autoclicker...
%PY% -m venv .venv || goto :fail
.venv\Scripts\python.exe -m pip install -q -r requirements.txt || goto :fail

choice /c YN /m "Add Autoclicker as a desktop app (Desktop and Start menu shortcuts)"
if errorlevel 2 goto :run

powershell -NoProfile -Command "$s=New-Object -ComObject WScript.Shell; foreach($d in @($s.SpecialFolders('Desktop'),$s.SpecialFolders('Programs'))){ $l=$s.CreateShortcut((Join-Path $d 'Autoclicker.lnk')); $l.TargetPath=(Resolve-Path '.venv\Scripts\pythonw.exe').Path; $l.Arguments=[char]34+(Resolve-Path 'autoclicker.py').Path+[char]34; $l.WorkingDirectory=(Get-Location).Path; $l.Save() }" || goto :fail
echo Shortcuts added. Do not move or delete this folder, the shortcuts point to it.

:run
start "" ".venv\Scripts\pythonw.exe" autoclicker.py
exit /b 0

:fail
echo Setup failed. See the messages above.
pause
exit /b 1
