@echo off
cd /d "%~dp0"
"C:\Users\Administrator\AppData\Local\Python\bin\python.exe" -X utf8 build.py
git add .
git commit -m "Update articles and sitemap"
git push origin main
echo.
echo [DONE] GitHub Pages ?? ?? ?? (? 1? ? ??)
pause
