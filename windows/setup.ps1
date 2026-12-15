#Requires -Version 5.1
param(
    [switch]$NoPath
)

$ErrorActionPreference = "Stop"

$RepoRoot = Split-Path -Parent $PSScriptRoot
$TargetDir = if ($env:AGENT_FACTORY_HOME) { $env:AGENT_FACTORY_HOME } else { Join-Path $env:USERPROFILE ".agent-factory" }

Write-Host "==> Setting up Agent Factory for Windows..."

# 1. Link or verify target directory (Junction requires no Admin privileges)
$ResolvedRepo = (Resolve-Path $RepoRoot).Path
if ($ResolvedRepo -ne $TargetDir) {
    if (Test-Path $TargetDir) {
        $item = Get-Item $TargetDir -Force
        if (-not ($item.Attributes -band [IO.FileAttributes]::ReparsePoint)) {
            Write-Error "$TargetDir already exists and is not a junction/symlink. Back it up or remove it first."
            exit 1
        }
        Remove-Item $TargetDir -Force
    }
    New-Item -ItemType Junction -Path $TargetDir -Target $ResolvedRepo | Out-Null
    Write-Host "  Linked $TargetDir -> $ResolvedRepo"
} else {
    Write-Host "  Using existing directory: $TargetDir"
}

# 2. Ensure local state directory exists
$StateDir = Join-Path $TargetDir "state"
if (-not (Test-Path $StateDir)) {
    New-Item -ItemType Directory -Path $StateDir | Out-Null
}

# 3. Verify Python 3.9+
$PythonCmd = Get-Command python -ErrorAction SilentlyContinue
if (-not $PythonCmd) { $PythonCmd = Get-Command python3 -ErrorAction SilentlyContinue }
if ($PythonCmd) {
    $PyVer = & $PythonCmd.Source -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')"
    Write-Host "  Python detected: $PyVer (stdlib only, zero pip packages required)"
} else {
    Write-Warning "Python 3.9+ not found on PATH. Install Python from python.org or winget."
}

# 4. Set User environment variables idempotently
if (-not $NoPath) {
    [Environment]::SetEnvironmentVariable("AGENT_FACTORY_HOME", $TargetDir, "User")
    $env:AGENT_FACTORY_HOME = $TargetDir

    $WinBin = Join-Path $TargetDir "windows\bin"
    $UserPath = [Environment]::GetEnvironmentVariable("Path", "User")
    $PathParts = if ($UserPath) { $UserPath -split ";" | Where-Object { $_ -ne "" } } else { @() }

    if ($PathParts -notcontains $WinBin) {
        $NewPath = (@($WinBin) + $PathParts) -join ";"
        [Environment]::SetEnvironmentVariable("Path", $NewPath, "User")
        $env:Path = "$WinBin;$env:Path"
        Write-Host "  Added $WinBin to User PATH"
    } else {
        Write-Host "  Already on User PATH: $WinBin"
    }
}

Write-Host ""
Write-Host "Setup complete! Next steps:"
Write-Host "  1. Open a new PowerShell/CMD window so PATH updates take effect"
Write-Host "  2. Customize model routing if needed: $TargetDir\config\models.yaml"
Write-Host "  3. Bootstrap any project repository:"
Write-Host "       cd C:\path\to\your-project"
Write-Host "       init-project-agents            # Standard .agents\ setup"
Write-Host "       init-project-agents --intellij # + GitHub Copilot / IntelliJ IDEA agents"
