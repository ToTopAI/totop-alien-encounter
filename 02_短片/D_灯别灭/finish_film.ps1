# Conform source images and stereo in the per-episode work folder. Publish verified local copies only with -Deliver.
[CmdletBinding()]
param([switch]$CheckOnly,[switch]$RebuildMix,[switch]$Deliver)
. "$PSScriptRoot\env.ps1"
$env:KEEP_TAKE='KEEP_4K'
$env:KEEP_WIDTH='2160'
function Invoke-KeepItOnStep {
    param([string]$Script,[string[]]$Options=@())
    & python -B $Script @Options
    if ($LASTEXITCODE -ne 0){throw "Step failed in $Script"}
}
if (!$CheckOnly){
    if ($RebuildMix){Invoke-KeepItOnStep -Script 'src/sound.py'}
    Invoke-KeepItOnStep -Script 'src/post/finish.py' -Options @('--complete')
    Invoke-KeepItOnStep -Script 'src/post/conform.py'
}
Invoke-KeepItOnStep -Script 'src/post/quality.py' -Options @('--workbench',"$validationRoot/scripts/video_workbench.py")
Invoke-KeepItOnStep -Script 'src/post/fidelity.py'
if ($Deliver){
    Invoke-KeepItOnStep -Script 'src/post/board.py'
    Invoke-KeepItOnStep -Script 'src/post/deliver.py'
    Invoke-KeepItOnStep -Script 'src/post/notes.py'
}

