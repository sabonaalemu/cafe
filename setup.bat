@echo off
cd /d "%~dp0"
python -m venv venv || goto :error
call venv\Scripts\activate.bat || goto :error
python -m pip install -r requirements.txt || goto :error
python manage.py makemigrations || goto :error
python manage.py migrate || goto :error
python manage.py seed_demo || goto :error
echo.
echo Setup finished. Double-click run.bat to start.
pause
exit /b 0
:error
echo.
echo Setup failed. Copy the message above.
pause
exit /b 1
