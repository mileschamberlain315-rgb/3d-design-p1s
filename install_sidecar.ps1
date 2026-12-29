param(
  [switch]$SkipPip
)
$ErrorActionPreference = "Stop"

$RepoDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$StudioDir = Join-Path $RepoDir "product_studio"
$SidecarDst = Join-Path $env:USERPROFILE ".gemini\config\sidecars\product_studio"
$ConfigJson = Join-Path $env:USERPROFILE ".gemini\config\config.json"

Write-Host "=== Installing 3D Product Studio Sidecar (Windows) ==="
$PythonBin = "python"
if (-not $SkipPip) {
  $VenvDir = Join-Path $StudioDir ".venv"
  if (-not (Test-Path $VenvDir)) {
    python -m venv $VenvDir
  }
  $PythonBin = Join-Path $VenvDir "Scripts\python.exe"
  & $PythonBin -m pip install --upgrade pip | Out-Null
  & $PythonBin -m pip install -r (Join-Path $StudioDir "requirements.txt")
}

New-Item -ItemType Directory -Force -Path $SidecarDst | Out-Null
Copy-Item (Join-Path $RepoDir "sidecars\product_studio\run_sidecar.py") (Join-Path $SidecarDst "run_sidecar.py") -Force

$Manifest = @{
  display_name = "3D Product Studio"
  description = "Exact 3d_ring_creator sidecar replica for Bambu Lab P1S 3D products & physics."
  command = $PythonBin
  args = @("run_sidecar.py")
  env = @{ PRODUCT_STUDIO_ROOT = $StudioDir }
  auto_start = $true
  restart_policy = "on-failure"
  max_restarts = 5
  has_web_ui = $true
  ui_config = @{
    display_name = "3D Product Studio"
    views = @(@{ path = "/"; entrypoint = "SIDECAR_UI_ENTRYPOINT_AUX_PANE"; title = "3D Product Studio" })
  }
} | ConvertTo-Json -Depth 6
Set-Content -Path (Join-Path $SidecarDst "sidecar.json") -Value $Manifest -Encoding UTF8

$ConfigParent = Split-Path -Parent $ConfigJson
New-Item -ItemType Directory -Force -Path $ConfigParent | Out-Null
$Cfg = @{}
if (Test-Path $ConfigJson) {
  try { $Cfg = Get-Content $ConfigJson -Raw | ConvertFrom-Json -AsHashtable } catch { $Cfg = @{} }
}
if (-not $Cfg.ContainsKey("sidecars")) { $Cfg["sidecars"] = @{} }
$Cfg["sidecars"]["product_studio"] = @{ enabled = $true }
Set-Content -Path $ConfigJson -Value ($Cfg | ConvertTo-Json -Depth 6) -Encoding UTF8

Write-Host "Installed! Restart Antigravity Desktop App and open sidecar://product_studio/"
