@echo off
setlocal
pushd "%~dp0"
"%SystemRoot%\System32\WindowsPowerShell\v1.0\powershell.exe" -NoProfile -ExecutionPolicy Bypass -File "%~dp0launch.ps1" -BM %*
set "BM_EXIT=%ERRORLEVEL%"
popd
if not "%BM_EXIT%"=="0" (
  echo Startup failed. See results\startup.log in the application folder.
  pause
)
exit /b %BM_EXIT%
