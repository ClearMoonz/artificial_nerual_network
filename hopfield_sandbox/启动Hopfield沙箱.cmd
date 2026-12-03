@echo off
setlocal
pushd "%~dp0"
"%SystemRoot%\System32\WindowsPowerShell\v1.0\powershell.exe" -NoProfile -ExecutionPolicy Bypass -File "%~dp0launch.ps1" %*
set "HOPFIELD_EXIT=%ERRORLEVEL%"
popd
if not "%HOPFIELD_EXIT%"=="0" (
  echo Startup failed. See results\startup.log in the application folder.
  pause
)
exit /b %HOPFIELD_EXIT%
