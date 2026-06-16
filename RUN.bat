@echo off
rem determine the directory where the batch file lives
set "SCRIPT_DIR=%~dp0"

rem if caller asked for setup, run the helper and exit
if "%1"=="setup" (
    powershell -ExecutionPolicy Bypass -File "%SCRIPT_DIR%setup_task.ps1"
    goto :EOF
)

rem call PowerShell using full path to avoid "path not found" errors when the \
rem task runs from a different working directory
powershell -ExecutionPolicy Bypass -File "%SCRIPT_DIR%auto_git_push.ps1" %*

rem the pause is useful only when run interactively; tasks should run hidden
if "%1"=="" pause
