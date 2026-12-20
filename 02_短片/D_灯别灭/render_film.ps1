# Create the 198 lit frames. Existing EXRs are retained. The other 42 frames are optical black.
[CmdletBinding()]
param([string]$Frames='23,137,211,218,106,161,1-174,211-234',[switch]$CpuDenoise)
. "$PSScriptRoot\env.ps1"
$project='project/KEEP_IT_ON_Release.blend'
$stamp=Get-Date -Format yyyyMMdd_HHmmss
$log="work/logs/render_$stamp.txt"
if (Test-Path -LiteralPath 'work/render/KEEP_4K/PAUSE') {throw "The take is paused. Resume only after the PAUSE flag is removed."}
$opts=@('--take','KEEP_4K','--frames',$Frames,'--width','2160','--tiles','1536','--minimum','16','--samples','64','--hero','88','--threshold','.027','--laptop')
if ($CpuDenoise){$opts+='--cpu-denoise'}
$ErrorActionPreference='Continue'
& $bl -b --factory-startup $project --python-exit-code 1 --python src/render.py -- @opts *> $log
$done=$LASTEXITCODE
Get-Content -LiteralPath $log -Tail 7
if ($done -ne 0) {throw "Cycles stopped. See $log. Complete EXRs can be resumed."}

