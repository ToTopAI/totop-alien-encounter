$ErrorActionPreference='Stop'
[Console]::OutputEncoding=[Text.Encoding]::UTF8
$root=$PSScriptRoot
Set-Location -LiteralPath $root
$work=Join-Path $root 'work'
foreach ($part in @('temp','bin','lib','blender','cache','cuda','optix','local','roaming','pip','pythonuser','render','preview','logs')) {
    [System.IO.Directory]::CreateDirectory((Join-Path $work $part)) | Out-Null
}
$env:TEMP="$work\temp"
$env:TMP=$env:TEMP
$env:TMPDIR=$env:TEMP
$env:PYTHONUTF8='1'
$env:PYTHONDONTWRITEBYTECODE='1'
$env:OPENCV_IO_ENABLE_OPENEXR='1'
$env:BLENDER_USER_RESOURCES="$work\blender"
$env:BLENDER_USER_CONFIG="$work\blender\config"
$env:BLENDER_USER_DATAFILES="$work\blender\datafiles"
$env:BLENDER_USER_SCRIPTS="$work\blender\scripts"
$env:BLENDER_USER_EXTENSIONS="$work\blender\extensions"
$env:CUDA_CACHE_PATH="$work\cuda"
$env:OPTIX_CACHE_PATH="$work\optix"
$env:XDG_CACHE_HOME="$work\cache"
$env:LOCALAPPDATA="$work\local"
$env:APPDATA="$work\roaming"
$env:PIP_CACHE_DIR="$work\pip"
$env:PYTHONPATH="$work\lib" + [IO.Path]::PathSeparator + $env:PYTHONPATH
$env:PATH="$work\bin;"+$env:PATH
$bl='C:\Program Files\Blender Foundation\Blender 5.2\blender.exe'
$validationRoot=(Resolve-Path -LiteralPath (Join-Path $root '../../tools')).Path
if ($env:BLENDER_BIN) { $bl=$env:BLENDER_BIN }
elseif (-not (Test-Path -LiteralPath $bl) -and (Get-Command blender -ErrorAction SilentlyContinue)) {
    $bl=(Get-Command blender).Source
}

$env:PYTHONUSERBASE="$work\pythonuser"
$env:OPENBLAS_NUM_THREADS='1'
$env:OMP_NUM_THREADS='8'
