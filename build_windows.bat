@echo off
setlocal
python -m pip install -r requirements.txt
python -m pip install pyinstaller

if exist assets\app_icon.ico (
    pyinstaller --noconfirm --clean --windowed --onedir --name ZipDrop --icon assets\app_icon.ico --collect-all customtkinter --collect-all tkinterdnd2 main.py
) else (
    pyinstaller --noconfirm --clean --windowed --onedir --name ZipDrop --collect-all customtkinter --collect-all tkinterdnd2 main.py
)

echo.
echo Build termine. Application : dist\ZipDrop\ZipDrop.exe
pause
