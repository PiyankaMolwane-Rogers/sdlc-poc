<#
.SYNOPSIS
  Temporarily prepends a Node installation folder to PATH and launches VS Code or an interactive PowerShell shell.

.DESCRIPTION
  This script is intended for environments where you cannot modify system environment variables. It sets the PATH
  for the current process (and child processes) so that `node` and `npm` are available. By default it launches
  Visual Studio Code from the current folder so the integrated terminal inherits the PATH. You can instead open
  an interactive PowerShell shell in the modified environment with -OpenShell.

.PARAMETER NodeDir
  Absolute path to the folder that contains node.exe (and npm.cmd). Example: C:\Users\YourName\local\node-v22.19.0

.PARAMETER OpenShell
  If present, the script will drop into an interactive PowerShell session with the temporary PATH set instead of launching VS Code.

.PARAMETER CodeExePath
  Optional path to VS Code executable (Code.exe). If omitted the script will attempt to use the `code` command on PATH.

.EXAMPLE
  .\use-node-and-code.ps1 -NodeDir "C:\Users\Molwane.Priyanka\local\node-v22.19.0"

.EXAMPLE
  .\use-node-and-code.ps1 -NodeDir "C:\node" -OpenShell

#>

param(
    [Parameter(Mandatory=$true)]
    [string]$NodeDir,

    [switch]$OpenShell,

    [string]$CodeExePath
)

function Write-Info($msg){ Write-Host $msg -ForegroundColor Cyan }
function Write-Warn($msg){ Write-Host $msg -ForegroundColor Yellow }
function Write-Err($msg){ Write-Host $msg -ForegroundColor Red }

if (-not (Test-Path -Path $NodeDir)){
    Write-Err "Node directory not found: $NodeDir"
    Write-Err "Please extract node.exe to that folder or pass the correct folder path."
    exit 2
}

$nodeExe = Join-Path $NodeDir 'node.exe'
if (-not (Test-Path -Path $nodeExe)){
    Write-Warn "node.exe not found inside $NodeDir. You may still have npm scripts if npm is present elsewhere."
}

# Prepend NodeDir to PATH for this process (and children)
$env:Path = "$NodeDir;" + $env:Path

try{
    $v = & node -v 2>$null
    if ($LASTEXITCODE -eq 0 -or $v) { Write-Info "Using node: $v" } else { Write-Warn "Node exists but calling 'node -v' failed." }
} catch {
    Write-Warn "Could not run 'node -v' — node may not be present in the specified directory."
}

if ($OpenShell){
    Write-Info "Opening new PowerShell with temporary PATH set. Close this shell to restore original PATH for parent process."
    powershell
    exit 0
}

# Launch VS Code (child process inherits PATH)
if ([string]::IsNullOrWhiteSpace($CodeExePath)){
    Write-Info "Launching VS Code using 'code' on PATH (must be on PATH or installed per-user)."
    # Attempt to run 'code .' ; if it fails, we'll show a helpful message.
    try{
        code .
    } catch {
        Write-Warn "Failed to launch 'code'. If VS Code isn't on PATH, pass -CodeExePath 'C:\path\to\Code.exe' or open VS Code manually from this shell."
        Write-Info "You can also run: `& \"$nodeExe\" -v` to check node directly from this shell."
    }
} else {
    if (-not (Test-Path -Path $CodeExePath)){
        Write-Err "Specified Code.exe path not found: $CodeExePath"
        exit 3
    }
    Write-Info "Launching VS Code from $CodeExePath"
    & "$CodeExePath" .
}
