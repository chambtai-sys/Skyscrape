# Skyscrape PowerShell tests — plain asserts, no Pester required.
# Run:  pwsh -File .\Skyscrape.Tests.ps1   (or Windows PowerShell 5.1)
$ErrorActionPreference = 'Stop'
Import-Module (Join-Path $PSScriptRoot 'Skyscrape.psd1') -Force

$script:Passed = 0
function Assert-True([bool]$Condition, [string]$Name) {
    if (-not $Condition) { throw "FAIL: $Name" }
    $script:Passed++
    Write-Host "ok - $Name"
}
function Assert-Equal($Actual, $Expected, [string]$Name) {
    if ($Actual -ne $Expected) {
        throw "FAIL: $Name (expected '$Expected', got '$Actual')"
    }
    $script:Passed++
    Write-Host "ok - $Name"
}

Assert-Equal (Get-SkyscrapeVersion) '2.0.0' 'version is 2.0.0'
Assert-True ((Get-SkyscrapeLogo) -match 'S │ K │ Y │ S │ C │ R │ A │ P │ E') 'logo spells SKYSCRAPE in keycaps'

$names = Get-SkyscrapePresetNames
foreach ($expected in @('qwerty','colemak','dvorak','workman')) {
    Assert-True ($names -contains $expected) "preset $expected exists"
}

foreach ($name in $names) {
    $layout = New-SkyscrapeLayout -Preset $name
    Assert-Equal $layout.Rows.Count 4 "$name has 4 rows"
    Assert-Equal $layout.Rows[0].Count 13 "$name number row"
    Assert-Equal $layout.Rows[1].Count 13 "$name top row"
    Assert-Equal $layout.Rows[2].Count 11 "$name home row"
    Assert-Equal $layout.Rows[3].Count 10 "$name bottom row"
}

$colemak = New-SkyscrapeLayout -Preset 'colemak'
Assert-Equal $colemak.Rows[2][3].Base 't' 'colemak home row has t under left index'
Assert-Equal $colemak.Rows[1][0].Shift 'Q' 'shift legend derived'

$swapped = Swap-SkyscrapeKey (New-SkyscrapeLayout -Preset 'qwerty') 'q' 'p'
Assert-Equal $swapped.Rows[1][0].Base 'p' 'swap moves p to q position'
Assert-Equal $swapped.Rows[1][9].Base 'q' 'swap moves q to p position'

$remapped = Set-SkyscrapeKey (New-SkyscrapeLayout -Preset 'qwerty') 'a' 'x'
Assert-Equal $remapped.Rows[2][0].Base 'x' 'remap sets base legend'

$shown = Show-SkyscrapeLayout -Layout $colemak
Assert-True ($shown -match 'Colemak') 'show renders layout name'

$tmp = Join-Path ([IO.Path]::GetTempPath()) ('skyscrape-tests-' + [Guid]::NewGuid())
New-Item -ItemType Directory -Path $tmp | Out-Null
try {
    $reg = Export-SkyscrapeLayout $colemak -Format 'reg' -OutPath (Join-Path $tmp 'c.reg')
    $regText = Get-Content $reg -Raw
    Assert-True ($regText -match 'Scancode Map') 'reg export has scancode map'
    Assert-True ($regText -match 'Windows Registry Editor') 'reg export header'

    $klc = Export-SkyscrapeLayout $colemak -Format 'klc' -OutPath (Join-Path $tmp 'c.klc')
    Assert-True ((Get-Content $klc -Raw) -match 'ENDKBD') 'klc export ends with ENDKBD'

    $ps1 = Export-SkyscrapeLayout $colemak -Format 'ps1' -OutPath (Join-Path $tmp 'c.ps1')
    Assert-True ((Get-Content $ps1 -Raw) -match 'ConvertTo-SkyscrapeText') 'ps1 emulator exported'

    $json = Export-SkyscrapeLayout $colemak -Format 'json'
    Assert-True (($json | ConvertFrom-Json).name -eq 'Colemak') 'json export round-trips name'
}
finally {
    Remove-Item $tmp -Recurse -Force -ErrorAction SilentlyContinue
}

Write-Host ''
Write-Host "All $script:Passed PowerShell tests passed."
