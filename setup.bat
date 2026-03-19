@echo off
echo ========================================
echo    🎯 CONFIGURANDO ANALISADOR BETANO
echo ========================================
echo.

echo 📦 Instalando dependências Python...
pip install -r backend\requirements.txt

echo.
echo 🌐 Instalando Playwright...
playwright install chromium

echo.
echo ✅ Instalação concluída!
echo.
echo Para iniciar o sistema:
echo   1. Abra dois terminais
echo   2. Terminal 1: python run.py
echo   3. Terminal 2: cd frontend ^&^& python -m http.server 5500
echo.
pause