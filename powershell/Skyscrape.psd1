@{
    RootModule        = 'Skyscrape.psm1'
    ModuleVersion     = '2.0.0'
    GUID              = 'b7e3c2a4-5f6d-4a1b-9c8e-2d3f4a5b6c7d'
    Author            = 'Perseu'
    Description       = 'Skyscrape for PowerShell: keyboard layout editor and exporter (REG/KLC/PS1).'
    PowerShellVersion = '5.1'
    FunctionsToExport = @(
        'Get-SkyscrapeLogo', 'Get-SkyscrapeVersion',
        'Get-SkyscrapePresetNames', 'New-SkyscrapeLayout',
        'Set-SkyscrapeKey', 'Swap-SkyscrapeKey', 'Show-SkyscrapeLayout',
        'Export-SkyscrapeLayout', 'Install-SkyscrapeRegistry',
        'Start-SkyscrapeEditor'
    )
    PrivateData       = @{
        PSData = @{
            Tags       = @('keyboard', 'layout', 'colemak', 'dvorak', 'workman')
            LicenseUri = 'https://github.com/chambtai-sys/Skyscrape/blob/main/LICENSE'
            ProjectUri = 'https://github.com/chambtai-sys/Skyscrape'
        }
    }
}
