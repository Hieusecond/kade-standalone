#requires -Version 5.1
[CmdletBinding()]
param(
    [string]$UserProfileOverride = "",
    [string]$LocalAppDataOverride = "",
    [string]$AppDataOverride = ""
)

$ErrorActionPreference = "Stop"
$Utf8NoBom = New-Object System.Text.UTF8Encoding($false)
function Write-Utf8NoBom([string]$Path, [string]$Content) { [System.IO.File]::WriteAllText($Path, $Content, $Utf8NoBom) }

$UserProf = if ($UserProfileOverride) { $UserProfileOverride } else { $env:USERPROFILE }
$LocalApp = if ($LocalAppDataOverride) { $LocalAppDataOverride } else { $env:LOCALAPPDATA }
$RoamingApp = if ($AppDataOverride) { $AppDataOverride } else { $env:APPDATA }
$GeminiCfg = Join-Path $UserProf ".gemini\config"
$KadeLocal = Join-Path $LocalApp "Kade-Standalone"
$BundleDst = Join-Path $RoamingApp "Autodesk\ApplicationPlugins\HieuInfraCadTool.bundle"

Write-Host "=== GO CAI DAT KADE STANDALONE ===" -ForegroundColor Yellow
foreach ($p in @((Join-Path $GeminiCfg "plugins\kade-autocad"),(Join-Path $GeminiCfg "skills\kade-autocad-core"),(Join-Path $GeminiCfg "rules\kade-persona.md"),(Join-Path $UserProf ".t3\skills\kade-autocad-core"),(Join-Path $UserProf ".t3\rules\kade-persona.md"),$KadeLocal,$BundleDst)) {
    if (Test-Path $p) { Remove-Item -Path $p -Recurse -Force; Write-Host "  [-] Da xoa: $p" -ForegroundColor DarkGray }
}
$ConfigJsonPath = Join-Path $GeminiCfg "config.json"
if (Test-Path $ConfigJsonPath) {
    $cfgObj = Get-Content $ConfigJsonPath -Raw -Encoding UTF8 | ConvertFrom-Json
    if ($cfgObj.plugins -and $cfgObj.plugins.PSObject.Properties["kade-autocad"]) {
        $cfgObj.plugins.PSObject.Properties.Remove("kade-autocad")
        Write-Utf8NoBom $ConfigJsonPath ($cfgObj | ConvertTo-Json -Depth 15)
        Write-Host "  [-] Da go plugin 'kade-autocad' khoi config.json" -ForegroundColor DarkGray
    }
}
$McpJsonPath = Join-Path $GeminiCfg "mcp_config.json"
if (Test-Path $McpJsonPath) {
    $mcpObj = Get-Content $McpJsonPath -Raw -Encoding UTF8 | ConvertFrom-Json
    if ($mcpObj.mcpServers -and $mcpObj.mcpServers.PSObject.Properties["sac-subassembly"]) {
        $mcpObj.mcpServers.PSObject.Properties.Remove("sac-subassembly")
        Write-Utf8NoBom $McpJsonPath ($mcpObj | ConvertTo-Json -Depth 15)
        Write-Host "  [-] Da go MCP 'sac-subassembly' khoi mcp_config.json" -ForegroundColor DarkGray
    }
}
Write-Host "[OK] Da go cai dat sach KADE Standalone. Cac plugin/MCP khac van giu nguyen." -ForegroundColor Green