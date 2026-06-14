$ErrorActionPreference = "Stop"

$ProjectRoot = Resolve-Path (Join-Path $PSScriptRoot "..\..")
$BotRoot = Join-Path $ProjectRoot "apps\discord-bot"
$VenvPython = Join-Path $BotRoot ".venv\Scripts\python.exe"
$Requirements = Join-Path $BotRoot "requirements.txt"

if (-not (Test-Path (Join-Path $ProjectRoot ".env"))) {
    Write-Error "Missing .env file at $ProjectRoot\.env"
}

if (-not (Test-Path $VenvPython)) {
    Write-Host "Creating Python virtual environment..."
    py -3.12 -m venv (Join-Path $BotRoot ".venv")
}

Write-Host "Installing dependencies..."
& $VenvPython -m pip install --upgrade pip
& $VenvPython -m pip install -r $Requirements

Write-Host "Starting HomeHub Discord bot..."
Push-Location $BotRoot
try {
    & $VenvPython -m bot.main
}
finally {
    Pop-Location
}
