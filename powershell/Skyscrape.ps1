<#
.SYNOPSIS
    Skyscrape 2.0.0 for PowerShell — keyboard layout editor and exporter.
.DESCRIPTION
    With no arguments, opens the interactive console editor.
    With -ExportFormat, runs silently and writes the export file.
.EXAMPLE
    .\Skyscrape.ps1
    Opens the interactive editor (Base/Shift/AltGr, remap, swap, presets).
.EXAMPLE
    .\Skyscrape.ps1 -Preset colemak -ExportFormat reg -OutPath colemak.reg
    Silently exports a Colemak registry scancode map.
.EXAMPLE
    .\Skyscrape.ps1 -Preset workman -ApplyRegistry
    Applies Workman via the registry (requires administrator + reboot).
#>
param(
    [ValidateSet('qwerty','colemak','dvorak','workman')]
    [string]$Preset = 'qwerty',
    [ValidateSet('reg','klc','ps1','json')]
    [string]$ExportFormat,
    [string]$OutPath,
    [switch]$ApplyRegistry
)

Import-Module (Join-Path $PSScriptRoot 'Skyscrape.psd1') -Force

if ($ApplyRegistry) {
    Install-SkyscrapeRegistry (New-SkyscrapeLayout -Preset $Preset)
    return
}

if ($ExportFormat) {
    if (-not $OutPath) { $OutPath = "$Preset.$ExportFormat" }
    $layout = New-SkyscrapeLayout -Preset $Preset
    $written = Export-SkyscrapeLayout $layout -Format $ExportFormat -OutPath $OutPath
    Write-Host "Wrote $written"
    return
}

Start-SkyscrapeEditor -Preset $Preset
