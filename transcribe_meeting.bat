@echo off
setlocal enabledelayedexpansion

echo.
echo  ============================================
echo          Meeting Transcriber
echo  ============================================
echo.

REM ── Effort ──────────────────────────────────
echo  How much effort? (accuracy vs speed)
echo.
echo    1  Fast     ^(base model^)
echo    2  Balanced ^(small model^)
echo    3  Good     ^(medium model^)  [default]
echo    4  Best     ^(large model — slowest, most accurate^)
echo.
set /p EFFORT="  Your choice (1-4, or Enter for Good): "

if "%EFFORT%"=="1" set MODEL=base
if "%EFFORT%"=="2" set MODEL=small
if "%EFFORT%"=="3" set MODEL=medium
if "%EFFORT%"=="4" set MODEL=large-v2
if not defined MODEL set MODEL=medium

echo.

REM ── Language ─────────────────────────────────
echo  Language? Common codes: en nl fr de es
set /p LANG="  Language code (or Enter for English): "
if "%LANG%"=="" set LANG=en

echo.
echo  ── Starting ────────────────────────────────
echo.

REM ── Video path ───────────────────────────────
if "%~1"=="" (
    python "%~dp0transcribe_meeting.py" --model %MODEL% --language %LANG%
) else (
    python "%~dp0transcribe_meeting.py" "%~1" --model %MODEL% --language %LANG%
)

echo.
if errorlevel 1 (
    echo  Something went wrong. See error above.
) else (
    echo  Transcript saved next to your video.
)

echo.
pause
