"""Generate the episode index from verified media. No re-encoding."""
from pathlib import Path
import json,hashlib,os
os.chdir(Path(__file__).resolve().parents[2])
r=Path('review/master01')
read=lambda p:json.loads(p.read_text(encoding='utf8'))
data=read(r/'master.json')
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert data['source_scene_sha256']==sha(Path('project/FETCH_Release.blend'))
rows=[]
for d in data['films']:
    k=d['role']
    p=Path(d['path'])
    assert p.stat().st_size==d['bytes'] and sha(p)==d['sha256']
    val=read(r/k/'validation.json')
    assert val['passed'] and val['sha256']==d['sha256']
    v,a=val['probe']['streams']
    assert int(v['nb_frames'])==240
    use={'phone':'社媒发布','uhd':'4K 播放','mezzanine':'4K 剪辑母版'}[k]
    fmt='H.264 High · AAC' if k!='mezzanine' else 'ProRes 422 HQ · 24 位 PCM'
    rows.append(f"| [{use}]({p.as_posix()}) | {v['width']} × {v['height']} | {fmt} | {d['bytes']/1e6:.1f} MB | {d['lufs']:.2f} LUFS | {d['true_peak']:.2f} dBTP | [报告](review/master01/{k}/validation.json) |")
rows='\n'.join(rows)
for d in data['stills']:assert sha(Path(d['path']))==d['sha256']
q=read(r/'mechanics.json')
assert q['long_teeth']==0 and q['legs_on_metal_106']==4
index=f"""# 诱饵 · FETCH

[播放 10 秒成片](master/FETCH_1080x1920.mp4)　[4K 原画幅](master/FETCH_4K.mp4)　[4K 剪辑母版](master/FETCH_4K_ProRes422HQ.mov)

第一人称科幻恐怖短片。逃跑的人把声饵丢进支廊，没想到它又被扔了回来。全片无对白、字幕、配乐或水印。

**封面**　[声饵](master/封面/FETCH_01_Beacon.jpg) 保留悬念。[追逐](master/封面/FETCH_02_Pursuit.jpg) 展示四足生物。两张均为本片调色帧，2160 × 3840，未叠加文字。

## 成片

9∶16 竖屏，24 帧/秒，BT.709，48 kHz 立体声。每个版本均为 10.000 秒，前 234 帧为各自独立渲染的 3D 画面，最后 6 帧全黑。三个文件已做完整解码、逐帧时间戳、响度和校验值检查。

| 文件用途 | 分辨率 | 编码 | 文件大小 | 综合响度 | 真峰值 | 验收 |
|---|---|---|---:|---:|---:|---|
{rows}

[关键帧总览](review/master01/phone/story.jpg)　[松指与抛出](review/master01/phone/throw.jpg)　[横穿](review/master01/phone/sprint.jpg)　[回抛](review/master01/phone/return.jpg)　[抬灯与切黑](review/master01/phone/reveal.jpg)

## 工程

[Blender 5.2 工程](project/FETCH_Release.blend)　[无损立体声混音](edit/master01/FETCH_film_mix.wav)　[分镜时间线与制作记录](src/master01/制作记录.md)　[素材信息](edit/master01/metadata.json)　[验收总表](review/master01/master.json)　[SHA-256](master/SHA256.txt)

打开工程后默认是第 106 帧。第 80 帧看拇指按键，第 89–90 帧看松指，第 184–190 帧看地板上的阴影，第 220 帧看贴脸。生物全身与正面特写分用两套模型，适合这条镜头路线。大幅改变机位前需补全背部贴图并核对头部衔接。

[渲染脚本](render_film.ps1) 和 [合成脚本](finish_film.ps1) 保留在本集目录。Blender 文件负责画面，调色、声音和切黑由合成脚本完成。原始画面、调色序列、预览片段和验收报告单独存放，成片目录只放通过检查的影片、封面和校验值。
"""
import re
for dest in re.findall(r'\]\(([^)]+)\)',index):
    assert Path(dest).is_file(),dest
out=Path('成片说明.md')
out.write_text(index,encoding='utf8')
print(rows)

