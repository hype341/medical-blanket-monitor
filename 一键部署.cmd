@echo off
setlocal
cd /d "%~dp0"

call "%~dp0deploy-all.cmd" %*
set "deploy_result=%errorlevel%"

echo.
if "%deploy_result%"=="0" (
  echo 一键部署完成。
) else (
  echo 一键部署失败，请查看上方错误和 output\deploy\last-deployment.json。
)
echo.
pause
exit /b %deploy_result%
