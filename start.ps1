$ErrorActionPreference = 'Stop'

$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$backend = Join-Path $root 'backend'
$frontend = Join-Path $root 'frontend'

Get-NetTCPConnection -LocalPort 3000 -State Listen -ErrorAction SilentlyContinue |
    ForEach-Object {
        Stop-Process -Id $_.OwningProcess -Force -ErrorAction SilentlyContinue
    }

Push-Location $frontend
try {
    npm install
    npm run build
} finally {
    Pop-Location
}

Start-Process -WindowStyle Hidden -FilePath powershell -ArgumentList @(
    '-NoProfile',
    '-ExecutionPolicy', 'Bypass',
    '-Command', "Set-Location '$backend'; python run.py"
)

Start-Sleep -Seconds 3
Start-Process "http://localhost:3000"
