@echo off
rem PRETTY_RUN_BEGIN
set "NOPAUSE=1"
if not defined PRETTY_MODE set "PRETTY_MODE=build-test"
set "PRETTY_PY=python"
where py >nul 2>&1 && set "PRETTY_PY=py -3"
if not defined PRETTY_RUN if exist "%~dp0tools\pretty_run.py" (
    set "PRETTY_RUN=1"
    %PRETTY_PY% "%~dp0tools\pretty_run.py" --wrap --mode %PRETTY_MODE% -- cmd /d /c "%~f0" %*
    exit /b
)
rem PRETTY_RUN_END
rem Keep the window open for people, never in automation (CI / HYDRA_UMC_CI).
set "KEEP_OPEN=pause"
if defined CI set "KEEP_OPEN=ver >nul"
if "%HYDRA_UMC_CI%"=="1" set "KEEP_OPEN=ver >nul"
REM ELECTRO-HOBBY-3D-UPDATER - build-test.bat
REM Non-mutating build verification: same install as build.bat, then the
REM real pytest suite. Never bumps a version or writes CHANGELOG.md.
REM GPL-3.0-or-later.
cd /d "%~dp0"

if not exist .venv (
    %PRETTY_PY% -m venv .venv
    if errorlevel 1 ( echo VENV CREATION FAILED. & %KEEP_OPEN% & exit /b 1 )
)
call .venv\Scripts\activate.bat
if errorlevel 1 ( echo VENV ACTIVATION FAILED. & %KEEP_OPEN% & exit /b 1 )

REM Dependencies are installed only when pyproject.toml changed since the
REM last run (see build-test.sh); otherwise only this project is relinked.
for /f "usebackq delims=" %%H in (`python -c "import hashlib; print(hashlib.sha256(open('pyproject.toml','rb').read()).hexdigest())"`) do set "WANT=%%H"
set "HAVE="
if exist .venv\.deps-installed set /p HAVE=<.venv\.deps-installed
if not "%HAVE%"=="%WANT%" (
    python -m pip install -e ".[dev]"
    if errorlevel 1 ( echo DEPENDENCY INSTALL FAILED. & %KEEP_OPEN% & exit /b 1 )
    > .venv\.deps-installed echo %WANT%
) else (
    python -m pip install --no-deps -e . >nul
    if errorlevel 1 ( echo PROJECT INSTALL FAILED. & %KEEP_OPEN% & exit /b 1 )
)

python -m pytest tests -q
if errorlevel 1 ( echo TESTS FAILED. & %KEEP_OPEN% & exit /b 1 )

echo BUILD_TEST_RESULT=PASS
%KEEP_OPEN%
