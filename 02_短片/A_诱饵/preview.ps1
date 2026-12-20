# Local editorial preview only. Existing artwork, scenes, masters and review MP4s are not replaced.
param(
    [ValidateSet('v02','v02B')][string]$Variant='v02B',
    [switch]$CheckOnly
)
. "$PSScriptRoot\env.ps1"
$Variant=if ($Variant -eq 'v02B') {'v02B'} else {'v02'}
$required=@{v01=@();v02=@();v02B=@()}
foreach ($i in 1..234) {
    $source='v01'
    if (($i -ge 82 -and $i -le 143) -or ($i -ge 192)) {$source='v02'}
    if ($Variant -eq 'v02B' -and (($i -ge 96 -and $i -le 124) -or ($i -ge 204))) {$source='v02B'}
    $required[$source]+=$i
}
foreach ($pack in @('v01','v02','v02B')) {
    if (!$required[$pack].Count) {continue}
    $tag='anim'+$pack.Substring(1)
    $missing=@($required[$pack] | Where-Object { -not (Test-Path -LiteralPath ("work\preview\$tag\{0:0000}.png" -f $_)) })
    Write-Output ("{0} / {1} frames, {2} missing" -f $tag,$required[$pack].Count,$missing.Count)
    if ($missing.Count) {
        if ($CheckOnly) {throw "Missing $tag frames"}
        & $bl -b --factory-startup "project/FETCH_$pack.blend" --python-exit-code 1 --python src/render_missing.py -- ($missing -join ',')
        if ($LASTEXITCODE -ne 0) {throw "Could not recover $pack frames"}
    }
}
if ($CheckOnly) {
    foreach ($item in @("project/FETCH_$Variant.blend",'edit/light.json','edit/FETCH_mix.wav')) {
        if (-not (Test-Path -LiteralPath $item)) {throw "Missing $item"}
    }
    Write-Output "$Variant cache ready"
    return
}
& $bl -b --factory-startup "project/FETCH_$Variant.blend" --python-exit-code 1 --python src/export_signal.py
if ($LASTEXITCODE -ne 0) {throw 'Lamp tracking failed'}
if (-not (Test-Path -LiteralPath 'edit/FETCH_mix.wav')) {
    python -B src/sound.py
    if ($LASTEXITCODE -ne 0) {throw 'Audio failed'}
}
if ($Variant -eq 'v02B') {python -B src/grade.py --short-lower} else {python -B src/grade.py}
if ($LASTEXITCODE -ne 0) {throw 'Encoding failed'}
$mp4="edit/candidate_$Variant.mp4"
& ffmpeg -nostdin -v error -xerror -i $mp4 -map 0:v -map 0:a -f null -
if ($LASTEXITCODE -ne 0) {throw 'Full decode failed'}
Write-Output $mp4
