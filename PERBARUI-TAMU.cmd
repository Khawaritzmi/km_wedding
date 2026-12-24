@echo off
cd /d "%~dp0"
python scripts\build.py
if errorlevel 1 (
  echo Periksa data tamu dan pesan kesalahan di atas.
  pause
  exit /b 1
)
echo Undangan lokal diperbarui. Periksa hasilnya sebelum mengunggah.
pause
