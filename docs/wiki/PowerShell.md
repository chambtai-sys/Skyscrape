# PowerShell Edition 🪟

The PowerShell edition lives in `powershell/` of the main repo since
2.0.0 (it used to be the separate Skyscrape-for-PowerShell repo).
Windows PowerShell 5.1 and PowerShell 7 are supported.

## Interactive editor

```powershell
cd powershell
.\Skyscrape.ps1
```

Commands: `show`, `layer base|shift|altgr`, `preset <name>`,
`remap <at> <new>`, `swap <a> <b>`, `export reg|klc|ps1|json <path>`,
`apply` (registry, admin), `help`, `quit`.

## Silent export

```powershell
.\Skyscrape.ps1 -Preset colemak -ExportFormat reg -OutPath colemak.reg
.\Skyscrape.ps1 -Preset dvorak  -ExportFormat klc -OutPath dvorak.klc
.\Skyscrape.ps1 -Preset workman -ApplyRegistry   # admin + reboot
```

## Module use

```powershell
Import-Module .\Skyscrape.psd1
$layout = New-SkyscrapeLayout -Preset colemak
$layout = Swap-SkyscrapeKey $layout 'q' 'p'
Show-SkyscrapeLayout $layout
Export-SkyscrapeLayout $layout -Format reg -OutPath mine.reg
```

Exports: `.reg` scancode map (admin + reboot), `.klc` for MSKLC,
`.ps1` text-translation emulator helper, `.json` shared layout format.
