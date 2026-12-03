param([switch]$SmokeTest, [switch]$BM)
$ErrorActionPreference = 'Stop'
try {
    $localPython = Join-Path $PSScriptRoot '.venv\Scripts\python.exe'
    if (Test-Path -LiteralPath $localPython) {
        $taskPython = $localPython
    } elseif (Test-Path -LiteralPath 'D:\program\anaconda\python.exe') {
        $taskPython = 'D:\program\anaconda\python.exe'
    } elseif (Get-Command python -ErrorAction SilentlyContinue) {
        $taskPython = (Get-Command python).Source
    } else {
        throw 'Python was not found. Install Python and requirements.txt dependencies.'
    }
    $env:PYTHONUTF8 = '1'
    $env:QT_QUICK_BACKEND = 'software'
    Set-Location -LiteralPath $PSScriptRoot
    Write-Host ('Starting Hopfield sandbox with: ' + $taskPython)
    $taskArgs = @((Join-Path $PSScriptRoot 'main.py'))
    if ($SmokeTest) { $taskArgs += '--smoke-test' }
    if ($BM) { $taskArgs += '--bm' }
    & $taskPython @taskArgs
    if ($LASTEXITCODE -ne 0) {
        Write-Host ('Startup failed. Log: ' + (Join-Path $PSScriptRoot 'results\startup.log')) -ForegroundColor Red
    }
    exit $LASTEXITCODE
} catch {
    Write-Host $_ -ForegroundColor Red
    exit 1
}
