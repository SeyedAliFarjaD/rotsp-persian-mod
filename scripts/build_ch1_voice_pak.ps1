<#
.SYNOPSIS
    Converts all 51 Chapter 1 Persian (tiny-ava v2 / Mana) 48 kHz WAVs into Wwise v150 (.wem)
    files and packs them together with the Persian fr-CA Game.locres into ROTSP_Persian_Ch1_P.pak.

.REQUIREMENTS
    Audiokinetic Wwise Authoring 2023.1.x (free non-commercial tier)
    matching WwiseBankVersion = 150 in Towers\Content\WWiseAudio\Init.bnk.
#>
param(
    [string]$WwiseConsole = "",
    [string]$WwiseProject = ""
)

$ErrorActionPreference = "Stop"
$Base = "C:\Users\AliFarjad\.gemini\antigravity\scratch\rotsp-persian-mod"
$Wsources = "$Base\work\ch1_wwise_sources.wsources"
$WemOut = "$Base\work\wem_ch1"
$MapJson = "$Base\work\ch1_wwise_wem_map.json"
$ModRoot = "$Base\work\mod_ch1_root"
$Repak = "$Base\tools\repak\repak.exe"
$OutPak = "C:\Program Files (x86)\Steam\steamapps\common\Revenge of the Savage Planet Demo\Windows\Towers\Content\Paks\~mods\ROTSP_Persian_Ch1_P.pak"

if (-not $WwiseConsole) {
    $found = Get-ChildItem "C:\Program Files (x86)\Audiokinetic","C:\Program Files\Audiokinetic" -Recurse -Filter "WwiseConsole.exe" -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($found) { $WwiseConsole = $found.FullName }
}

if (-not $WwiseConsole -or -not (Test-Path $WwiseConsole)) {
    throw "WwiseConsole.exe not found. Install Audiokinetic Wwise 2023.1.x and pass -WwiseConsole and -WwiseProject."
}
if (-not $WwiseProject -or -not (Test-Path $WwiseProject)) {
    throw "Pass -WwiseProject pointing to a blank Wwise 2023.1 .wproj file (with 'Vorbis Quality High' Conversion ShareSet)."
}

New-Item -ItemType Directory -Force -Path $WemOut | Out-Null
Write-Host "Converting 51 Persian WAVs -> WEM (Wwise 2023.1 / Custom Vorbis)..."
& $WwiseConsole convert-external-source $WwiseProject --source-file $Wsources --output $WemOut --platform Windows
if ($LASTEXITCODE -ne 0) { throw "WwiseConsole failed with exit code $LASTEXITCODE" }

# Stage each generated .wem into its exact Media/French/<XX>/<ID>.wem path
$map = Get-Content $MapJson -Raw -Encoding UTF8 | ConvertFrom-Json
$copied = 0
foreach ($entry in $map) {
    foreach ($t in $entry.matched_targets) {
        $wid = $t.source_id
        $src = Get-ChildItem $WemOut -Recurse -Filter "$wid.wem" | Select-Object -First 1
        if (-not $src) {
            Write-Warning "Missing generated WEM: $wid.wem"
            continue
        }
        $dst = Join-Path $ModRoot ($t.target_wem_path -replace '/', '\')
        New-Item -ItemType Directory -Force -Path (Split-Path $dst -Parent) | Out-Null
        Copy-Item $src.FullName $dst -Force
        $copied++
    }
}
Write-Host "Staged $copied / 51 exact Media/French/*.wem files into mod root."

Write-Host "Repacking ROTSP_Persian_Ch1_P.pak (text + voice)..."
& $Repak pack --version V11 --mount-point "../../../" --path-hash-seed 3605875493 $ModRoot $OutPak
if ($LASTEXITCODE -ne 0) { throw "repak failed with exit code $LASTEXITCODE" }

& $Repak info $OutPak
Write-Host "DONE! Install location: $OutPak"
