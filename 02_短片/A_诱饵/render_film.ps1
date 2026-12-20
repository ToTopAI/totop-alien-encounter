# Produce only the 234 photographed frames. Optical black comes from the edit.
param([string]$Frames='220,89,90,102,114,155,185,211,216,234,1,63,148,1-234',[switch]$CpuDenoise)
. "$PSScriptRoot\env.ps1"
$ErrorActionPreference='Continue'
$env:PYTHONUSERBASE="$work\pythonuser"
$env:OMP_NUM_THREADS='12'
$env:OPENBLAS_NUM_THREADS='1'
$project='project/FETCH_Release.blend'
$runlog="work/logs/filmFull.txt"
$opts=@('--take','FETCH_4K','--frames',$Frames,'--width','2160','--samples','40','--minimum','12','--threshold','0.036','--hero','64','--tiles','1536','--laptop')
if ($CpuDenoise) {$opts+='--cpu-denoise'}
$stamp=Get-Date -Format yyyyMMdd_HHmmss
if (Test-Path -LiteralPath $runlog) { Copy-Item -LiteralPath $runlog -Destination "work/logs/before_$stamp.txt" }
& $bl -b --factory-startup $project --python-exit-code 1 --python src/master01/cycles.py -- @opts *> $runlog
$done=$LASTEXITCODE
Get-Content $runlog -Tail 9
if ($done -ne 0) {throw "Cycles stopped with exit code $done. Complete, closed EXRs are preserved."}

