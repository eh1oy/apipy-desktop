@chcp 65001 >nul
@echo off
cls
echo   ____  _    _ _____ _      _____  
echo  ^|  _ \^| ^|  ^| ^|_   _^| ^|    ^|  __ \ 
echo  ^| ^|_) ^| ^|  ^| ^| ^| ^| ^|    ^| ^|  ^| ^|
echo  ^|  _ ^<^| ^|  ^| ^| ^| ^| ^|    ^| ^|  ^| ^|
echo  ^| ^|_) ^| ^|__^| ^|_^| ^|_^| ^|____^| ^|__^| ^|
echo  ^|____/ \____/^|_____^|______^|_____/ 
echo.
echo.

if not exist "main.py" (
    echo Ошибка: файл main.py не найден в текущей папке.
    pause
    exit /b
)

py -m pip install pyinstaller --no-input >nul 2>&1
py -m PyInstaller --onefile --windowed main.py

echo.
echo Сборка завершена.
pause