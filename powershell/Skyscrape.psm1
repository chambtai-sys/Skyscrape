# Skyscrape for PowerShell 2.0.0 — part of the main Skyscrape repo.
# Interactive keyboard layout editor + silent export (REG / KLC / PS1).
# Compatible with Windows PowerShell 5.1 and PowerShell 7.

$script:Version = '2.0.0'
$script:PresetFile = Join-Path $PSScriptRoot 'presets.json'
$script:Scancodes = @(
    @(0x29,0x02,0x03,0x04,0x05,0x06,0x07,0x08,0x09,0x0A,0x0B,0x0C,0x0D),
    @(0x10,0x11,0x12,0x13,0x14,0x15,0x16,0x17,0x18,0x19,0x1A,0x1B,0x2B),
    @(0x1E,0x1F,0x20,0x21,0x22,0x23,0x24,0x25,0x26,0x27,0x28),
    @(0x2C,0x2D,0x2E,0x2F,0x30,0x31,0x32,0x33,0x34,0x35)
)
$script:ShiftMap = @{
    '`'='~'; '1'='!'; '2'='@'; '3'='#'; '4'='$'; '5'='%'; '6'='^'
    '7'='&'; '8'='*'; '9'='('; '0'=')'; '-'='_'; '='='+'; '['='{'
    ']'='}'; '\'='|'; ';'=':'; "'"='"'; ','='<'; '.'='>'; '/'='?'
}
$script:AltGrMap = @{
    'e'=[char]0x20AC; 'c'=[char]0x00A9; 'r'=[char]0x00AE
    'a'=[char]0x00E0; 's'=[char]0x00DF; 'u'=[char]0x00B5
}

function Get-SkyscrapeLogo {
    return @"
               ╷               ╷
              ▄▄▄             ▄▄▄
      ▄▄▄     █░█     ▄▄▄     █░█
      █░█ ▄▄▄ █░█ ▄▄▄ █░█     █░█ ▄▄▄
  ▄▄▄ █░█ █░█ █░█ █░█ █░█ ▄▄▄ █░█ █░█
  █░█ █░█ █░█ █░█ █░█ █░█ █░█ █░█ █░█
  ▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀
┌───┬───┬───┬───┬───┬───┬───┬───┬───┐
│ S │ K │ Y │ S │ C │ R │ A │ P │ E │
└───┴───┴───┴───┴───┴───┴───┴───┴───┘
   design your keyboard like a skyline
"@
}

function Get-SkyscrapeVersion { return $script:Version }

function Get-SkyscrapePresetNames {
    $data = Get-Content $script:PresetFile -Raw | ConvertFrom-Json
    return @($data.PSObject.Properties.Name | Sort-Object)
}

function script:New-Key([string]$Base) {
    $shift = $Base
    if ($Base -match '^[a-z]$') { $shift = $Base.ToUpper() }
    elseif ($script:ShiftMap.ContainsKey($Base)) { $shift = $script:ShiftMap[$Base] }
    $altgr = ''
    if ($script:AltGrMap.ContainsKey($Base)) { $altgr = [string]$script:AltGrMap[$Base] }
    return [PSCustomObject]@{ Base = $Base; Shift = $shift; AltGr = $altgr }
}

function New-SkyscrapeLayout {
    param([string]$Preset = 'qwerty')
    $data = Get-Content $script:PresetFile -Raw | ConvertFrom-Json
    $name = $Preset.ToLower()
    if (-not $data.PSObject.Properties[$name]) {
        throw "Unknown preset '$Preset'. Choose: $((Get-SkyscrapePresetNames) -join ', ')"
    }
    $rows = @()
    foreach ($rowString in $data.$name) {
        $row = @()
        foreach ($ch in $rowString.ToCharArray()) { $row += script:New-Key ([string]$ch) }
        $rows += ,$row
    }
    $title = (Get-Culture).TextInfo.ToTitleCase($name)
    return [PSCustomObject]@{ Name = $title; Rows = $rows }
}

function script:Find-Key($Layout, [string]$Legend) {
    for ($r = 0; $r -lt $Layout.Rows.Count; $r++) {
        for ($c = 0; $c -lt $Layout.Rows[$r].Count; $c++) {
            if ($Layout.Rows[$r][$c].Base -eq $Legend) {
                return [PSCustomObject]@{ Row = $r; Col = $c }
            }
        }
    }
    return $null
}

function Set-SkyscrapeKey {
    param($Layout, [string]$At, [string]$Base,
          [ValidateSet('Base','Shift','AltGr')][string]$Layer = 'Base')
    $pos = script:Find-Key $Layout $At
    if (-not $pos) { throw "Key '$At' not found in layout." }
    $Layout.Rows[$pos.Row][$pos.Col].$Layer = $Base
    return $Layout
}

function Swap-SkyscrapeKey {
    param($Layout, [string]$A, [string]$B)
    $pa = script:Find-Key $Layout $A
    $pb = script:Find-Key $Layout $B
    if (-not $pa) { throw "Key '$A' not found in layout." }
    if (-not $pb) { throw "Key '$B' not found in layout." }
    $tmp = $Layout.Rows[$pa.Row][$pa.Col]
    $Layout.Rows[$pa.Row][$pa.Col] = $Layout.Rows[$pb.Row][$pb.Col]
    $Layout.Rows[$pb.Row][$pb.Col] = $tmp
    return $Layout
}

function Show-SkyscrapeLayout {
    param($Layout, [ValidateSet('Base','Shift','AltGr')][string]$Layer = 'Base')
    $lines = @("$($Layout.Name)  [$Layer layer]")
    $stagger = @(0, 1, 2, 3)
    for ($r = 0; $r -lt $Layout.Rows.Count; $r++) {
        $pad = ' ' * $stagger[$r]
        $cells = @()
        foreach ($key in $Layout.Rows[$r]) {
            $legend = $key.$Layer
            if (-not $legend) { $legend = ' ' }
            $cells += $legend.PadLeft(2).PadRight(3)
        }
        $lines += $pad + '[' + ($cells -join '][') + ']'
    }
    return ($lines -join "`n")
}

function script:Get-RemapPairs($Layout) {
    $qwerty = New-SkyscrapeLayout -Preset 'qwerty'
    $home = @{}
    for ($r = 0; $r -lt 4; $r++) {
        for ($c = 0; $c -lt $qwerty.Rows[$r].Count; $c++) {
            $home[$qwerty.Rows[$r][$c].Base] = $script:Scancodes[$r][$c]
        }
    }
    $pairs = @()
    for ($r = 0; $r -lt 4; $r++) {
        for ($c = 0; $c -lt $Layout.Rows[$r].Count; $c++) {
            $src = $script:Scancodes[$r][$c]
            $base = $Layout.Rows[$r][$c].Base
            if ($home.ContainsKey($base) -and $home[$base] -ne $src) {
                $pairs += [PSCustomObject]@{ Source = $src; Target = $home[$base] }
            }
        }
    }
    return $pairs
}

function script:Get-ScancodeMapBytes($Layout) {
    $pairs = @(script:Get-RemapPairs $Layout)
    $bytes = New-Object System.Collections.Generic.List[byte]
    foreach ($i in 1..8) { $bytes.Add(0) }
    $count = $pairs.Count + 1
    $bytes.Add([byte]($count -band 0xFF)); $bytes.Add(0); $bytes.Add(0); $bytes.Add(0)
    foreach ($p in $pairs) {
        $bytes.Add([byte]($p.Target -band 0xFF)); $bytes.Add(0)
        $bytes.Add([byte]($p.Source -band 0xFF)); $bytes.Add(0)
    }
    foreach ($i in 1..4) { $bytes.Add(0) }
    return $bytes.ToArray()
}

function Export-SkyscrapeLayout {
    param($Layout,
          [ValidateSet('reg','klc','ps1','json')][string]$Format = 'reg',
          [string]$OutPath)
    $content = $null
    switch ($Format) {
        'reg' {
            $bytes = script:Get-ScancodeMapBytes $Layout
            $hex = ($bytes | ForEach-Object { '{0:x2}' -f $_ }) -join ','
            $content = @"
Windows Registry Editor Version 5.00

; Skyscrape layout: $($Layout.Name)
; Import as administrator, then sign out / reboot.
[HKEY_LOCAL_MACHINE\SYSTEM\CurrentControlSet\Control\Keyboard Layout]
"Scancode Map"=hex:$hex
"@
        }
        'klc' {
            $lines = @("KBD`t$($Layout.Name.ToLower())`t`"$($Layout.Name) (Skyscrape)`"",
                       '', 'SHIFTSTATE', '0', '1', '2', '', 'LAYOUT',
                       '// SC`tVK_`tCap`tBase`tShift`tAltGr')
            for ($r = 0; $r -lt 4; $r++) {
                for ($c = 0; $c -lt $Layout.Rows[$r].Count; $c++) {
                    $key = $Layout.Rows[$r][$c]
                    $vk = 'OEM'; $cap = '0'
                    if ($key.Base -match '^[a-z]$') { $vk = $key.Base.ToUpper(); $cap = '1' }
                    $altgr = '-1'
                    if ($key.AltGr) { $altgr = '{0:x4}' -f [int][char]$key.AltGr }
                    $lines += ('{0:x2}`t{1}`t{2}`t{3:x4}`t{4:x4}`t{5}' -f `
                        $script:Scancodes[$r][$c], $vk, $cap,
                        [int][char]$key.Base, [int][char]$key.Shift, $altgr)
                }
            }
            $lines += @('', 'ENDKBD')
            $content = $lines -join "`r`n"
        }
        'ps1' {
            $mapLines = @()
            $qwerty = New-SkyscrapeLayout -Preset 'qwerty'
            for ($r = 0; $r -lt 4; $r++) {
                for ($c = 0; $c -lt $Layout.Rows[$r].Count; $c++) {
                    $from = $qwerty.Rows[$r][$c].Base
                    $to = $Layout.Rows[$r][$c].Base
                    if ($from -ne $to) {
                        $mapLines += "    '{0}' = '{1}'" -f ($from -replace "'","''"), ($to -replace "'","''")
                    }
                }
            }
            $content = @"
# Skyscrape layout emulator: $($Layout.Name) (generated by Skyscrape 2.0.0)
# Translates text typed as QWERTY into this layout. For a real system
# layout use the .reg export or build the .klc with MSKLC.
`$SkyscrapeMap = @{
$($mapLines -join "`n")
}
function ConvertTo-SkyscrapeText([string]`$Text) {
    -join (`$Text.ToCharArray() | ForEach-Object {
        if (`$SkyscrapeMap.ContainsKey([string]`$_)) { `$SkyscrapeMap[[string]`$_] } else { `$_ }
    })
}
"@
        }
        'json' {
            $rows = @()
            foreach ($row in $Layout.Rows) {
                $rows += ,@($row | ForEach-Object {
                    @{ base = $_.Base; shift = $_.Shift } })
            }
            $content = @{ name = $Layout.Name; rows = $rows } |
                ConvertTo-Json -Depth 5
        }
    }
    if ($OutPath) {
        Set-Content -Path $OutPath -Value $content -Encoding UTF8
        return $OutPath
    }
    return $content
}

function Install-SkyscrapeRegistry {
    param($Layout)
    $identity = [Security.Principal.WindowsIdentity]::GetCurrent()
    $principal = New-Object Security.Principal.WindowsPrincipal($identity)
    if (-not $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
        throw 'Applying the registry scancode map requires an elevated (administrator) PowerShell.'
    }
    $bytes = script:Get-ScancodeMapBytes $Layout
    Set-ItemProperty -Path 'HKLM:\SYSTEM\CurrentControlSet\Control\Keyboard Layout' `
        -Name 'Scancode Map' -Value $bytes -Type Binary
    Write-Host 'Scancode map written. Sign out or reboot to apply.'
}

function Start-SkyscrapeEditor {
    param([string]$Preset = 'qwerty')
    $layout = New-SkyscrapeLayout -Preset $Preset
    $layer = 'Base'
    Write-Host (Get-SkyscrapeLogo)
    Write-Host "Skyscrape $script:Version for PowerShell — type 'help' for commands."
    while ($true) {
        Write-Host ''
        Write-Host (Show-SkyscrapeLayout -Layout $layout -Layer $layer)
        $inputLine = Read-Host 'skyscrape'
        if (-not $inputLine) { continue }
        $parts = $inputLine.Trim() -split '\s+'
        switch ($parts[0].ToLower()) {
            'help' {
                Write-Host 'show | layer base|shift|altgr | preset <name>'
                Write-Host 'remap <at> <new> | swap <a> <b>'
                Write-Host 'export reg|klc|ps1|json <path> | apply | quit'
            }
            'show' { }
            'layer' {
                if ($parts.Count -ge 2) {
                    $layer = (Get-Culture).TextInfo.ToTitleCase($parts[1].ToLower())
                    if ($layer -eq 'Altgr') { $layer = 'AltGr' }
                }
            }
            'preset' {
                try { $layout = New-SkyscrapeLayout -Preset $parts[1] }
                catch { Write-Host $_.Exception.Message }
            }
            'remap' {
                try { $layout = Set-SkyscrapeKey $layout $parts[1] $parts[2] -Layer $layer }
                catch { Write-Host $_.Exception.Message }
            }
            'swap' {
                try { $layout = Swap-SkyscrapeKey $layout $parts[1] $parts[2] }
                catch { Write-Host $_.Exception.Message }
            }
            'export' {
                try {
                    $path = Export-SkyscrapeLayout $layout -Format $parts[1] -OutPath $parts[2]
                    Write-Host "Wrote $path"
                } catch { Write-Host $_.Exception.Message }
            }
            'apply' {
                try { Install-SkyscrapeRegistry $layout }
                catch { Write-Host $_.Exception.Message }
            }
            'quit' { return }
            'exit' { return }
            default { Write-Host "Unknown command '$($parts[0])'. Type 'help'." }
        }
    }
}

Export-ModuleMember -Function Get-SkyscrapeLogo, Get-SkyscrapeVersion,
    Get-SkyscrapePresetNames, New-SkyscrapeLayout, Set-SkyscrapeKey,
    Swap-SkyscrapeKey, Show-SkyscrapeLayout, Export-SkyscrapeLayout,
    Install-SkyscrapeRegistry, Start-SkyscrapeEditor
