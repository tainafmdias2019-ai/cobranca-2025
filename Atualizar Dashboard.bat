@echo off
title Atualizar Dashboard Cobranca 2025
color 0A
echo.
echo ========================================
echo   ATUALIZANDO DASHBOARD COBRANCA 2025
echo ========================================
echo.
echo Por favor, aguarde...
echo.

cd /d "..\Cobrança FC"
python "dashboard_futurista.py"

if %errorlevel% equ 0 (
    echo.
    echo ========================================
    echo   DASHBOARD ATUALIZADO COM SUCESSO!
    echo ========================================
    echo.
    echo Abrindo dashboard...
    timeout /t 2 /nobreak >nul
    start "" "dashboard.html"
) else (
    echo.
    echo ========================================
    echo   ERRO AO ATUALIZAR DASHBOARD
    echo ========================================
    echo.
    echo Verifique se:
    echo - A planilha "Fechamento cobranca 25.xlsx" esta acessivel
    echo - O Python esta instalado
    echo - As bibliotecas necessarias estao instaladas
    echo.
    pause
)

timeout /t 3 /nobreak >nul
exit
