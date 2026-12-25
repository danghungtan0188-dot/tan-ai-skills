@echo off
rem Mo cua so dung video tu Excel (khong can AI). Bam dup file nay.
cd /d "%~dp0"
where python >nul 2>nul || (echo Chua cai Python. Cai Python 3 tu python.org roi mo lai. & pause & exit /b 1)
start "" pythonw -X utf8 "skills\bien-tap-video-thong-minh-song-ngu-tan\scripts\menu_khuon.py"
