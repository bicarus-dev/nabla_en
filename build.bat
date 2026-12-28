@echo off
setlocal
pushd "%~dp0" || exit /b 1
set "PY=.venv\Scripts\python.exe"

if not exist "%PY%" (
    python -m venv .venv || goto failed
)
"%PY%" -m pip --version >nul 2>&1 || "%PY%" -m ensurepip || goto failed
"%PY%" -m pip install --disable-pip-version-check -r requirements-installer.txt || goto failed
"%PY%" -B build_installer.py || goto failed

echo.
echo Built "%CD%\build\nabla_en.exe"
popd
pause
exit /b 0

:failed
echo.
echo Build failed. Check the errors above.
popd
pause
exit /b 1
