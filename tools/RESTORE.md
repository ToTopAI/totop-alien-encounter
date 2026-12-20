# Restoring the production · 恢复工程

## Open, watch or download

Clone the repository to the drive where you want to work. The clone includes the 1080p MP4s, four covers, scene files, sound, scripts, review materials and development documents. Choose one of the [release scenes](../01_共享资产/README.md) for inspection in Blender 5.2 LTS. The camera animation, models and textures are in the scene. Sound, display transforms and the closing black frames are applied during finishing.

```powershell
git clone https://github.com/ToTopAI/totop-alien-encounter.git
Set-Location -LiteralPath totop-alien-encounter
python -B tools/restore.py all --list
```

The download utility requires Python 3.11 or newer and uses only the standard library. It verifies each download by size and SHA-256, extracts to the original episode folder and skips matching files. It stops on conflicts to protect local edits. Rerun the same command to resume. Use a fresh checkout when restoring a historical cut.

| Goal · 用途 | Command · 在仓库根目录运行 | Release size |
| --- | --- | ---: |
| Both social, 4K and editing masters | `python -B tools/restore.py films` | 1.89 GB |
| FETCH original renders | `python -B tools/restore.py frames --film FETCH` | 5.93 GB |
| KEEP IT ON original renders | `python -B tools/restore.py frames --film KEEP_IT_ON` | 5.17 GB |
| The segment containing frame 211 | `python -B tools/restore.py frames --film KEEP_IT_ON --frame 211` | 354 MB |
| Development previews, test renders and image reviews | `python -B tools/restore.py studies` | 2.74 GB |
| Everything in the three releases | `python -B tools/restore.py all` | 15.74 GB |
| Verify a complete restoration offline | `python -B tools/restore.py all --check` | No download |

[Manual downloads](DOWNLOADS.md) are available by shot. To use previously downloaded files, add `--from-dir PATH` pointing to a directory containing the relevant release files. The source ZIPs in that directory will be preserved. For automatic downloads the utility uses `.restore-cache` under the checkout and frees each temporary archive after successful extraction.

## 中文操作说明

只想看成片或打开工程时，克隆仓库即可。仓库里的 1080p 版本和 Releases 里的同名文件完全相同。恢复脚本只补缺失素材，遇到同名但内容不同的文件会停止。可用 `--list` 预览下载清单，用 `--check` 逐文件核验。只取一条片时加 `--film FETCH` 或 `--film KEEP_IT_ON`。未拍剧本和选题也包含在仓库内。

每个 ZIP 都能独立解压，手动解压请选择仓库根目录。原始画面是 2160 × 3840 的半精度 OpenEXR，帧号从 1 开始。所有黑屏都由合成脚本补入。

| 影片 | 有画面的帧 | 后期黑场 | 解压位置 |
| --- | --- | --- | --- |
| 诱饵 | 1–234 | 235–240 | `02_短片/A_诱饵/work/render/FETCH_4K` |
| 灯别灭 | 1–174、211–234 | 175–210、235–240 | `02_短片/D_灯别灭/work/render/KEEP_4K` |

## Finish from the original EXRs · 从原始画面重做后期

The production used Windows, PowerShell 7, Blender 5.2.0 LTS, FFmpeg 7.1 with ffprobe, zscale and ProRes support, and Python 3.12. The [Python package list](requirements.txt) records the versions used. The original Cycles render scripts expect an NVIDIA OptiX device. Finishing existing EXRs runs separately from the 3D render.

先下载对应短片的原始帧，使用新的工作副本执行合成。每条片的 16 位 TIFF 中间帧需约 12 GB，建议每片额外预留 25 GB 以上可用空间。缓存、包安装临时文件和渲染输出可留在项目所在盘。在仓库根目录的 PowerShell 7 中运行以下命令。

```powershell
$env:TEMP = Join-Path $PWD '.restore-cache'
[IO.Directory]::CreateDirectory($env:TEMP) | Out-Null
$env:TMP = $env:TEMP
$env:TMPDIR = $env:TEMP
python -m venv .venv
. .\.venv\Scripts\Activate.ps1
python -m pip install --no-cache-dir -r tools/requirements.txt
python -B tools/restore.py frames --film FETCH
python -B tools/restore.py frames --film KEEP_IT_ON
```

确保 `ffmpeg` 与 `ffprobe` 在 PATH 中。Blender 安装位置不同时，将 `BLENDER_BIN` 指向可执行文件，将 `FETCH_OCIO` 和 `KEEP_OCIO` 指向 Blender 5.2 的 `datafiles/colormanagement/config.ocio`。随后按需运行其中一条或两条。

```powershell
& './02_短片/A_诱饵/finish_film.ps1' -SkipMix
& './02_短片/D_灯别灭/finish_film.ps1'
```

以上命令使用随仓库提供的最终混音，从 EXR 做调色、编码和质检。《诱饵》候选文件写入 `edit/master01/candidates`，《灯别灭》写入 `edit/checks`。原始成片放在 `master` 中。若要重拍，仅在新副本中运行各集的 `render_film.ps1`。渲染器会跳过已存在的帧。原机位的手电、动作和声音说明见[《诱饵》制作记录](../02_短片/A_诱饵/src/master01/制作记录.md)与[《灯别灭》制作记录](../02_短片/D_灯别灭/src/制作记录.md)。

## Scope and integrity · 归档范围

- [Release catalog](catalog.json), [original frame checksums](frames-index.json) and [development file checksums](studies-index.json) record individual file names, sizes and hashes.
- The published copies use relative project paths in Blender, image metadata and production reports. Original video masters and WAV files retain their source bytes. Blender file hashes refer to the portable copies.
- The original production reports are preserved. The bundled [FFmpeg checker](scripts/video_workbench.py) supplies the validation interface for future rebuilds. Rendering results can vary with Blender, drivers and color management versions.
- 早期试验脚本归档在各集的 `src/archive` 中。会改写工作文件的历史迁移脚本保存为纯文本。日常制作请从正式工程和当集根目录的脚本开始。
- 运行日志、第三方软件、环境缓存、同一母版的重复副本及可从原始帧生成的临时 TIFF 未重复存储。剪辑母版采用 ProRes 422 HQ 和 24 位 PCM。

[Back to the series · 返回首页](../README.md)

