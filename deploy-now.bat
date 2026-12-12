@echo off
cd /d "%~dp0"
python build.py
git add .
git commit -m "Update articles and sitemap"
git push origin main
echo.
echo [DONE] GitHub Pages ?? ?? ?? (? 1? ? ??)
pause
