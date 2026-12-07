#requires -Version 5.1
[CmdletBinding()]
param(
    [string]$UserProfileOverride = "",
    [string]$LocalAppDataOverride = "",
    [string]$AppDataOverride = ""
)

$ErrorActionPreference = "Stop"
$Utf8NoBom = New-Object System.Text.UTF8Encoding($false)

function Write-Utf8NoBom([string]$Path, [string]$Content) {
    $parent = Split-Path -Parent $Path
    if ($parent -and -not (Test-Path $parent)) { New-Item -ItemType Directory -Path $parent -Force | Out-Null }
    [System.IO.File]::WriteAllText($Path, $Content, $Utf8NoBom)
}
function Strip-BomInTree([string]$RootDir) {
    if (-not (Test-Path $RootDir)) { return }
    Get-ChildItem -Path $RootDir -Recurse -File -Include "*.md","*.json" -ErrorAction SilentlyContinue | ForEach-Object {
        $bytes = [System.IO.File]::ReadAllBytes($_.FullName)
        if ($bytes.Length -ge 3 -and $bytes[0] -eq 0xEF -and $bytes[1] -eq 0xBB -and $bytes[2] -eq 0xBF) {
            $clean = New-Object byte[] ($bytes.Length - 3)
            [System.Array]::Copy($bytes, 3, $clean, 0, $clean.Length)
            [System.IO.File]::WriteAllBytes($_.FullName, $clean)
        }
    }
}
function Ensure-JsonObject($Parent, [string]$PropName) {
    $prop = $Parent.PSObject.Properties[$PropName]
    if (-not $prop -or $null -eq $prop.Value) {
        $obj = New-Object PSObject
        $Parent | Add-Member -MemberType NoteProperty -Name $PropName -Value $obj -Force
        return $obj
    }
    return $prop.Value
}

$RepoRoot = Split-Path -Parent $PSScriptRoot
$UserProf = if ($UserProfileOverride) { $UserProfileOverride } else { $env:USERPROFILE }
$LocalApp = if ($LocalAppDataOverride) { $LocalAppDataOverride } else { $env:LOCALAPPDATA }
$RoamingApp = if ($AppDataOverride) { $AppDataOverride } else { $env:APPDATA }

$GeminiCfg = Join-Path $UserProf ".gemini\config"
$KadeLocal = Join-Path $LocalApp "Kade-Standalone"
$BundleDst = Join-Path $RoamingApp "Autodesk\ApplicationPlugins\HieuInfraCadTool.bundle"

Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "  CAI DAT KADE STANDALONE (AutoCAD + Civil 3D .pkt Suite)" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan

Write-Host "`n[1/5] Cai dat Plugin kade-autocad & merge config.json..." -ForegroundColor Yellow
$PluginDst = Join-Path $GeminiCfg "plugins\kade-autocad"
if (Test-Path $PluginDst) { Remove-Item -Path $PluginDst -Recurse -Force }
New-Item -ItemType Directory -Path $PluginDst -Force | Out-Null
Copy-Item -Path (Join-Path $RepoRoot "plugin\*") -Destination $PluginDst -Recurse -Force

$ConfigJsonPath = Join-Path $GeminiCfg "config.json"
$cfgObj = if (Test-Path $ConfigJsonPath) { Get-Content $ConfigJsonPath -Raw -Encoding UTF8 | ConvertFrom-Json } else { New-Object PSObject }
$pluginsNode = Ensure-JsonObject $cfgObj "plugins"
$kadeEntry = New-Object PSObject
$kadeEntry | Add-Member -MemberType NoteProperty -Name "enabled" -Value $true -Force
$pluginsNode | Add-Member -MemberType NoteProperty -Name "kade-autocad" -Value $kadeEntry -Force
Write-Utf8NoBom $ConfigJsonPath ($cfgObj | ConvertTo-Json -Depth 15)

Write-Host "[2/5] Dong bo Skill kade-autocad-core & Rule kade-persona.md..." -ForegroundColor Yellow
foreach ($d in @((Join-Path $KadeLocal "skills\kade-autocad-core"), (Join-Path $GeminiCfg "skills\kade-autocad-core"))) {
    if (Test-Path $d) { Remove-Item -Path $d -Recurse -Force }
    New-Item -ItemType Directory -Path $d -Force | Out-Null
    Copy-Item -Path (Join-Path $RepoRoot "plugin\skills\kade-autocad-core\*") -Destination $d -Recurse -Force
}
foreach ($d in @((Join-Path $KadeLocal "rules"), (Join-Path $GeminiCfg "rules"))) {
    New-Item -ItemType Directory -Path $d -Force | Out-Null
    Copy-Item -Path (Join-Path $RepoRoot "plugin\rules\kade-persona.md") -Destination (Join-Path $d "kade-persona.md") -Force
}
$T3Root = Join-Path $UserProf ".t3"
if (Test-Path $T3Root) {
    $t3Skill = Join-Path $T3Root "skills\kade-autocad-core"
    $t3RuleDir = Join-Path $T3Root "rules"
    if (Test-Path $t3Skill) { Remove-Item -Path $t3Skill -Recurse -Force }
    New-Item -ItemType Directory -Path $t3Skill, $t3RuleDir -Force | Out-Null
    Copy-Item -Path (Join-Path $RepoRoot "plugin\skills\kade-autocad-core\*") -Destination $t3Skill -Recurse -Force
    Copy-Item -Path (Join-Path $RepoRoot "plugin\rules\kade-persona.md") -Destination (Join-Path $t3RuleDir "kade-persona.md") -Force
    Write-Host "  -> Da dong bo sang T3 Code ($T3Root)" -ForegroundColor DarkGray
}

Write-Host "[3/5] Cai dat MCP sac-subassembly & merge mcp_config.json..." -ForegroundColor Yellow
$LocalSacDst = Join-Path $KadeLocal "mcp\sac-subassembly"
if (Test-Path $LocalSacDst) { Remove-Item -Path $LocalSacDst -Recurse -Force }
New-Item -ItemType Directory -Path $LocalSacDst -Force | Out-Null
Copy-Item -Path (Join-Path $RepoRoot "mcp\sac-subassembly\*") -Destination $LocalSacDst -Recurse -Force

$McpJsonPath = Join-Path $GeminiCfg "mcp_config.json"
$mcpObj = if (Test-Path $McpJsonPath) { Get-Content $McpJsonPath -Raw -Encoding UTF8 | ConvertFrom-Json } else { New-Object PSObject }
$serversNode = Ensure-JsonObject $mcpObj "mcpServers"
$sacEntry = [ordered]@{
    command = "python"
    args    = @((Join-Path $LocalSacDst "mcp_sac_server.py"))
    env     = [ordered]@{ PYTHONIOENCODING = "utf-8"; PYTHONDONTWRITEBYTECODE = "1" }
}
$serversNode | Add-Member -MemberType NoteProperty -Name "sac-subassembly" -Value $sacEntry -Force
Write-Utf8NoBom $McpJsonPath ($mcpObj | ConvertTo-Json -Depth 15)

Write-Host "[4/5] Cai dat / Hot-swap KADE TOOLS bundle..." -ForegroundColor Yellow
$BundleSrc = Join-Path $RepoRoot "bundle\HieuInfraCadTool.bundle"
$BundleDstWin64 = Join-Path $BundleDst "Contents\Win64"
New-Item -ItemType Directory -Path $BundleDstWin64 -Force | Out-Null
Get-ChildItem -Path $BundleDstWin64 -Filter "*.old_*.dll" -ErrorAction SilentlyContinue | Remove-Item -Force -ErrorAction SilentlyContinue

$srcDll = Join-Path $BundleSrc "Contents\Win64\KadeTools_v361.dll"
$dstDll = Join-Path $BundleDstWin64 "KadeTools_v361.dll"
if (Test-Path $dstDll) {
    try { Remove-Item -Path $dstDll -Force -ErrorAction Stop }
    catch {
        $bak = "KadeTools_v361.old_$(Get-Date -Format 'yyyyMMddHHmmss').dll"
        Rename-Item -Path $dstDll -NewName $bak -Force
        Write-Host "  -> Hot-swap DLL dang khoa sang $bak" -ForegroundColor DarkYellow
    }
}
Copy-Item -Path $srcDll -Destination $dstDll -Force
Copy-Item -Path (Join-Path $BundleSrc "PackageContents.xml") -Destination (Join-Path $BundleDst "PackageContents.xml") -Force

Write-Host "[5/5] Chuan hoa UTF-8 no-BOM cho .gemini\config..." -ForegroundColor Yellow
Strip-BomInTree $GeminiCfg

$verInfo = $null
$verPath = Join-Path $RepoRoot "VERSION.json"
if (Test-Path $verPath) { $verInfo = Get-Content $verPath -Raw -Encoding UTF8 | ConvertFrom-Json }
$foundCads = @()
foreach ($y in @("2025","2026","2027")) {
    foreach ($root in @("C:\Program Files\Autodesk","D:\Program Files\Autodesk")) {
        $cp = Join-Path $root "AutoCAD $y"
        if (Test-Path (Join-Path $cp "acad.exe")) {
            $rt = "unknown"
            $rtFile = Join-Path $cp "acdbmgd.runtimeconfig.json"
            if (Test-Path $rtFile) { try { $rt = (Get-Content $rtFile -Raw | ConvertFrom-Json).runtimeOptions.tfm } catch {} }
            $foundCads += "AutoCAD $y ($rt)"
        }
    }
}
$pyVer = "NOT FOUND"; try { $pyVer = (& python --version 2>&1) -join " " } catch {}

Write-Host "`n==================== KET QUA CAI DAT ====================" -ForegroundColor Green
Write-Host "  Phien ban Kade   : v$($verInfo.version) | DLL TFM: $($verInfo.tfm) | Lenh CAD: $($verInfo.commandCount)"
Write-Host "  AutoCAD tren may : $(if ($foundCads.Count -gt 0) { $foundCads -join ', ' } else { 'Chua phat hien (2025-2027)' })"
Write-Host "  Python           : $pyVer"
Write-Host "  Lenh CAD chinh   : KADE_CAUKIEN, KADE_CHUANHOA, KADE_DOIKHUNG, VECONG, VEHOGA, VERANH, VETUONGCHAN, VEMUONG, VECONGTRON"
Write-Host "  Luu y            : Khoi dong lai AutoCAD (neu dang mo) va Antigravity de nap day du Plugin + MCP."
Write-Host "=========================================================" -ForegroundColor Green