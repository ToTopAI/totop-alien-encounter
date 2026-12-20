# Repeat the low-cost V03 edit without touching the delivered movies.
param([switch]$CheckOnly)
. "$PSScriptRoot\env.ps1"
$required=@{v01=@(144..191);v02=@(131..143);v03=@(1..130)+@(192..234)}
foreach ($pack in @('v01','v02','v03')) {
    $tag='anim'+$pack.Substring(1)
    $missing=@($required[$pack] | Where-Object { -not (Test-Path -LiteralPath ("work\preview\$tag\{0:0000}.png" -f $_)) })
    Write-Output ("{0} / {1} frames, {2} missing" -f $tag,$required[$pack].Count,$missing.Count)
    if ($missing.Count) {
        if ($CheckOnly) { throw "Missing $tag frames" }
        & $bl -b --factory-startup "project/FETCH_$pack.blend" --python-exit-code 1 --python src/v03/render_missing.py -- ($missing -join ',')
        if ($LASTEXITCODE -ne 0) {throw "Could not recover $pack frames"}
    }
}
foreach ($item in @('project/FETCH_v03.blend','edit/FETCH_mix.wav')) {
    if (-not (Test-Path -LiteralPath $item)) {throw "Missing $item"}
}
if ($CheckOnly) {
    if (-not (Test-Path -LiteralPath 'edit/light03.json')) {throw 'Missing tracked light positions'}
    Write-Output 'V03 cache ready'
    return
}
& $bl -b --factory-startup project/FETCH_v03.blend --python-exit-code 1 --python src/v03/export_signal.py
if ($LASTEXITCODE -ne 0) {throw 'Lamp tracking failed'}
python -B src/v03/grade.py
if ($LASTEXITCODE -ne 0) {throw 'Encoding failed'}
$mp4='edit/candidate_v03.mp4'
& ffmpeg -nostdin -v error -xerror -i $mp4 -map 0:v -map 0:a -f null -
if ($LASTEXITCODE -ne 0) {throw 'Full decode failed'}
Write-Output $mp4

