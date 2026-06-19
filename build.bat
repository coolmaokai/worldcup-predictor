@echo off
chcp 65001
echo ========================================
echo   World Cup Predictor v9.1 - Build
echo ========================================
echo.

cd /d "%~dp0"

if exist build rmdir /s /q build
if exist dist  rmdir /s /q dist

pyinstaller --noconfirm --onefile --windowed ^
  --name "WorldCupPredictor_v9.1" ^
  --icon "assets\worldcup_predictor_icon.ico" ^
  --hidden-import "requests" ^
  --hidden-import "urllib3" ^
  --hidden-import "PIL" ^
  --hidden-import "license_manager" ^
  --hidden-import "i18n" ^
  --hidden-import "prediction_contract" ^
  --hidden-import "daily_brief" ^
  --hidden-import "poisson_model" ^
  --hidden-import "live_odds" ^
  --hidden-import "prediction_log" ^
  --hidden-import "reconcile" ^
  --hidden-import "sporttery_odds" ^
  --hidden-import "odds_anomaly" ^
  --add-data "config.py;." ^
  --add-data "football_data.py;." ^
  --add-data "score_analyzer.py;." ^
  --add-data "odds_analyzer.py;." ^
  --add-data "referee_factor.py;." ^
  --add-data "odds_enhanced_v2.py;." ^
  --add-data "odds_learning_engine.py;." ^
  --add-data "license_manager.py;." ^
  --add-data "i18n.py;." ^
  --add-data "api_client.py;." ^
  --add-data "prediction_contract.py;." ^
  --add-data "daily_brief.py;." ^
  --add-data "daily_brief.json;." ^
  --add-data "poisson_model.py;." ^
  --add-data "live_odds.py;." ^
  --add-data "prediction_log.py;." ^
  --add-data "reconcile.py;." ^
  --add-data "sporttery_odds.py;." ^
  --add-data "odds_anomaly.py;." ^
  --add-data "assets\worldcup_predictor_icon.ico;assets" ^
  main.py

echo.
if exist "dist\WorldCupPredictor_v9.1.exe" (
    echo Build OK!
    echo EXE: %cd%\dist\WorldCupPredictor_v9.1.exe
    echo.
    echo Copying to Desktop...
    copy "dist\WorldCupPredictor_v9.1.exe" "%USERPROFILE%\Desktop\WorldCupPredictor_v9.1.exe"
    copy "daily_brief.json" "%USERPROFILE%\Desktop\daily_brief.json"
    echo Done!
) else (
    echo Build FAILED!
)

echo.
pause
