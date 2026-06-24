$ErrorActionPreference = "Stop"

$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$Backend = Join-Path $Root "backend"
$Python = "C:\Users\lx\AppData\Local\Programs\Python\Python312\python.exe"
$Cloudflared = Get-ChildItem "$env:LOCALAPPDATA\Microsoft\WinGet\Packages" -Recurse -Filter cloudflared.exe -ErrorAction SilentlyContinue |
    Select-Object -First 1 -ExpandProperty FullName

if (-not (Test-Path $Python)) {
    throw "Python not found: $Python"
}

if (-not $Cloudflared) {
    throw "cloudflared not found. Install it with: winget install --id Cloudflare.cloudflared --exact"
}

Get-CimInstance Win32_Process |
    Where-Object { $_.Name -match "ngrok|cloudflared" -or ($_.Name -eq "python.exe" -and $_.CommandLine -match "uvicorn app.main:app") } |
    ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }

Start-Sleep -Seconds 2

Start-Process -FilePath $Python `
    -ArgumentList @("-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--proxy-headers") `
    -WorkingDirectory $Backend `
    -WindowStyle Hidden `
    -RedirectStandardOutput (Join-Path $Backend "server.out.log") `
    -RedirectStandardError (Join-Path $Backend "server.err.log")

Start-Sleep -Seconds 4

$CloudflaredErr = Join-Path $Root "cloudflared.err.log"
$CloudflaredOut = Join-Path $Root "cloudflared.out.log"
Remove-Item -LiteralPath $CloudflaredErr, $CloudflaredOut -Force -ErrorAction SilentlyContinue

Start-Process -FilePath $Cloudflared `
    -ArgumentList @("tunnel", "--url", "http://127.0.0.1:8000", "--no-autoupdate") `
    -WorkingDirectory $Root `
    -WindowStyle Hidden `
    -RedirectStandardOutput $CloudflaredOut `
    -RedirectStandardError $CloudflaredErr

Write-Host "Starting Cloudflare Tunnel..."
for ($i = 0; $i -lt 30; $i++) {
    Start-Sleep -Seconds 1
    if (Test-Path $CloudflaredErr) {
        $Log = Get-Content $CloudflaredErr -Raw
        $Match = [regex]::Match($Log, "https://[a-z0-9-]+\.trycloudflare\.com")
        if ($Match.Success) {
            Write-Host "Public URL: $($Match.Value)"
            Write-Host "Mobile AI: $($Match.Value)/m"
            Write-Host "Desktop AI: $($Match.Value)/ai"
            exit 0
        }
    }
}

Write-Host "Tunnel is starting, but no URL was found yet. Check: $CloudflaredErr"
