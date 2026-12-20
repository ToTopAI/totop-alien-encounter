# Rebuild only from complete 4K negatives. Do not replace an existing deliverable.
[CmdletBinding()]
param([switch]$CheckOnly,[switch]$SkipMix,[switch]$Deliver)
. "$PSScriptRoot\env.ps1"
$env:OMP_NUM_THREADS='6'
$env:OPENBLAS_NUM_THREADS='1'
$env:PYTHONUSERBASE="$work\pythonuser"
function Invoke-FetchStep {
    param([string]$Script, [string[]]$Options = @())
    & python -B "src/master01/$Script" @Options
    if ($LASTEXITCODE -ne 0) {throw "FETCH step failed in $Script"}
}
$validation = "$validationRoot/scripts/video_workbench.py"
if (!$CheckOnly) {
    if (!$SkipMix) {Invoke-FetchStep -Script 'mix.py'}
    Invoke-FetchStep -Script 'finish.py' -Options @('--complete')
    Invoke-FetchStep -Script 'conform.py'
}
Invoke-FetchStep -Script 'quality.py' -Options @('--workbench',$validation)
Invoke-FetchStep -Script 'fidelity.py'
if ($Deliver) {
    Invoke-FetchStep -Script 'deliver.py'
    Invoke-FetchStep -Script 'notes.py'
}

