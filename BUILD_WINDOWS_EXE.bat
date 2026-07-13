@echo off
setlocal
cd /d "%~dp0"

echo ==========================================
echo Pixel Desktop Cat - Portable EXE Builder
echo ==========================================

where py >nul 2>nul
if %errorlevel%==0 (
    set PYTHON_CMD=py
) else (
    set PYTHON_CMD=python
)

%PYTHON_CMD% --version
if errorlevel 1 (
    echo.
    echo Python bulunamadi.
    echo Python 3.10 veya daha yenisini kurup tekrar deneyin.
    pause
    exit /b 1
)

echo.
echo Gerekli paketler kuruluyor...
%PYTHON_CMD% -m pip install --upgrade pip
%PYTHON_CMD% -m pip install -r requirements-build.txt
if errorlevel 1 (
    echo Paket kurulumu basarisiz.
    pause
    exit /b 1
)

echo.
echo Eski build dosyalari temizleniyor...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist

echo.
echo Windows EXE olusturuluyor...
%PYTHON_CMD% -m PyInstaller --noconfirm --clean PixelDesktopCat.spec
if errorlevel 1 (
    echo EXE olusturma basarisiz.
    pause
    exit /b 1
)

echo.
echo Portable paket hazirlaniyor...
if exist release rmdir /s /q release
mkdir release
copy /y "dist\PixelDesktopCat.exe" "release\PixelDesktopCat.exe" >nul
copy /y "README.txt" "release\README.txt" >nul

powershell -NoProfile -ExecutionPolicy Bypass -Command ^
  "Compress-Archive -Path 'release\*' -DestinationPath 'PixelDesktopCat_Portable.zip' -Force"

echo.
echo TAMAMLANDI
echo EXE: %cd%\release\PixelDesktopCat.exe
echo ZIP: %cd%\PixelDesktopCat_Portable.zip
echo.
pause
