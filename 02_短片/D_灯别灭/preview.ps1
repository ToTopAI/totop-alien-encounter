# Make a new local timing and lighting proof of the release scene, separate from the original preview.
[CmdletBinding()]
param([string]$Take='review02')
. "$PSScriptRoot\env.ps1"
if ($Take -notmatch '^[a-zA-Z][a-zA-Z0-9_]{0,26}$' -or $Take -in @('KEEP_4K','preview01','proof01')){throw 'Use a new preview name.'}
$env:KEEP_TAKE=$Take
$env:KEEP_WIDTH='540'
$ErrorActionPreference='Continue'
& $bl -b --factory-startup project/KEEP_IT_ON_Release.blend --python-exit-code 1 --python src/render.py -- --width 540 --samples 13 --hero 18 --threshold .074 --minimum 6 --take $Take --laptop *> "work/logs/$Take.txt"
if ($LASTEXITCODE -ne 0){throw "Preview render stopped. See work/logs/$Take.txt"}
$ErrorActionPreference='Stop'
& python -B src/post/finish.py --complete
if ($LASTEXITCODE -ne 0){throw 'Preview grade failed.'}
& python -B src/post/conform.py
if ($LASTEXITCODE -ne 0){throw 'Preview encoding failed.'}
& python -B src/post/quality.py --workbench "$validationRoot/scripts/video_workbench.py"
if ($LASTEXITCODE -ne 0){throw 'Preview QC failed.'}

