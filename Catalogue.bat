@echo off
title NGnior Conception - Architecture Digital Gallery
color 0B
echo.
echo ================================================
echo   NGnior Conception - Catalogue Digital
echo ================================================
echo.
echo Verification de Python...

REM Verifie si Python est installe
python --version >nul 2>&1
if errorlevel 1 (
    echo.
    echo [ERREUR] Python n'est pas installe ou pas dans le PATH
    echo.
    echo Veuillez installer Python depuis python.org
    echo Ou ajouter Python au PATH systeme
    echo.
    pause
    exit /b 1
)

echo [OK] Python detecte
echo.
echo Lancement de l'application...
echo.

REM Lance l'application via main.py
python main.py

REM Gestion des erreurs
if errorlevel 1 (
    echo.
    echo ================================================
    echo [ERREUR] L'application a rencontre un probleme
    echo ================================================
    echo.
    echo Verifiez que tous les fichiers sont presents :
    echo   - main.py
    echo   - interface_catalogue.py
    echo   - moteur_catalogue.py
    echo   - gestionnaire_images.py
    echo.
    echo Si le probleme persiste, contactez le support.
    echo.
    pause
    exit /b 1
)

REM Si tout s'est bien passe (fermeture normale)
exit /b 0