param(
    [string]$ServerHost = "172.20.10.12",
    [string]$ServerUser = "h",
    [string]$CameraHost = "172.20.10.10",
    [string]$CameraUser = "lg",
    [string]$PlatformServerHost = "",
    [int]$PlatformServerPort = 80,
    [string]$ServerKeyPath = "$env:USERPROFILE\.ssh\blanket_deploy_ed25519",
    [string]$CameraKeyPath = "$env:USERPROFILE\.ssh\blanket_camera_deploy_ed25519",
    [switch]$SkipBuild
)

$ErrorActionPreference = "Stop"
$projectRoot = Split-Path -Parent $PSScriptRoot
$startedAt = Get-Date
$reportDirectory = Join-Path $projectRoot "output\deploy"
$reportPath = Join-Path $reportDirectory "last-deployment.json"

if (-not $PlatformServerHost) {
    $PlatformServerHost = $ServerHost
}

Write-Host ""
Write-Host "=== 医用智能毯平台一键部署 ===" -ForegroundColor Cyan
Write-Host "网站服务器：$ServerHost"
Write-Host "摄像头节点：$CameraHost"
Write-Host "平台地址：  http://${PlatformServerHost}:${PlatformServerPort}"
Write-Host ""

if (-not (Test-Path -LiteralPath $ServerKeyPath)) {
    throw "缺少服务器部署密钥：$ServerKeyPath"
}
if (-not (Test-Path -LiteralPath $CameraKeyPath)) {
    throw "缺少摄像头部署密钥：$CameraKeyPath"
}

$serverOk = $false
$cameraOk = $false
$health = $null

try {
    Write-Host "[1/3] 发布网站和 Java 后端..." -ForegroundColor Yellow
    $serverArgs = @{
        ServerHost = $ServerHost
        ServerUser = $ServerUser
        KeyPath = $ServerKeyPath
    }
    if ($SkipBuild) {
        $serverArgs.SkipBuild = $true
    }
    & (Join-Path $PSScriptRoot "deploy.ps1") @serverArgs
    $serverOk = $true

    Write-Host "[2/3] 验证网站、后端和 MQTT..." -ForegroundColor Yellow
    $healthUrl = "http://$ServerHost/api/health"
    for ($attempt = 1; $attempt -le 20; $attempt++) {
        try {
            $health = Invoke-RestMethod -Uri $healthUrl -TimeoutSec 5
            if ($health.status -eq "UP" -and $health.mqttConnected -eq $true) {
                break
            }
        } catch {
            if ($attempt -eq 20) {
                throw "网站健康检查失败：$healthUrl"
            }
        }
        Start-Sleep -Seconds 2
    }
    if ($health.status -ne "UP" -or $health.mqttConnected -ne $true) {
        throw "网站已发布，但后端或 MQTT 状态不正常"
    }

    Write-Host "[3/3] 发布摄像头和 MediaMTX..." -ForegroundColor Yellow
    & (Join-Path $PSScriptRoot "camera\deploy.ps1") `
        -ServerHost $CameraHost `
        -ServerUser $CameraUser `
        -PlatformServerHost $PlatformServerHost `
        -PlatformServerPort $PlatformServerPort `
        -KeyPath $CameraKeyPath
    $cameraOk = $true

    $finishedAt = Get-Date
    $report = [ordered]@{
        success = $true
        startedAt = $startedAt.ToString("o")
        finishedAt = $finishedAt.ToString("o")
        durationSeconds = [math]::Round(($finishedAt - $startedAt).TotalSeconds, 1)
        server = [ordered]@{
            host = $ServerHost
            user = $ServerUser
            url = "http://$ServerHost/"
            deployed = $serverOk
            status = $health.status
            mqttConnected = $health.mqttConnected
        }
        camera = [ordered]@{
            host = $CameraHost
            user = $CameraUser
            platformHost = $PlatformServerHost
            platformPort = $PlatformServerPort
            deployed = $cameraOk
        }
    }
    New-Item -ItemType Directory -Force -Path $reportDirectory | Out-Null
    $report | ConvertTo-Json -Depth 6 | Set-Content -LiteralPath $reportPath -Encoding UTF8

    Write-Host ""
    Write-Host "=== 一键部署成功 ===" -ForegroundColor Green
    Write-Host "网站：http://$ServerHost/"
    Write-Host "健康：status=$($health.status), mqttConnected=$($health.mqttConnected)"
    Write-Host "摄像头：$CameraHost"
    Write-Host "报告：$reportPath"
    exit 0
} catch {
    $errorMessage = $_.Exception.Message
    $finishedAt = Get-Date
    $report = [ordered]@{
        success = $false
        startedAt = $startedAt.ToString("o")
        finishedAt = $finishedAt.ToString("o")
        durationSeconds = [math]::Round(($finishedAt - $startedAt).TotalSeconds, 1)
        error = $errorMessage
        server = [ordered]@{
            host = $ServerHost
            deployed = $serverOk
        }
        camera = [ordered]@{
            host = $CameraHost
            deployed = $cameraOk
        }
    }
    New-Item -ItemType Directory -Force -Path $reportDirectory | Out-Null
    $report | ConvertTo-Json -Depth 6 | Set-Content -LiteralPath $reportPath -Encoding UTF8
    Write-Host ""
    Write-Host "=== 一键部署失败 ===" -ForegroundColor Red
    Write-Host $errorMessage -ForegroundColor Red
    Write-Host "报告：$reportPath"
    exit 1
}
