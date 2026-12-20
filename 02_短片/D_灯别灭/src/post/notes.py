"""Release notes derived from verified output records."""
from pathlib import Path
import json,hashlib
from conform import ROOT,REF,AUDIO,sha,SPECS,verify_basic
r=lambda x:json.loads(Path(x).read_text(encoding='utf8'))
meta=r(REF/'master.json');scene=r('review/verify_scene.json')
assert meta['source_scene_sha256']==scene['sha256']==sha('project/KEEP_IT_ON_Release.blend')
assert r(REF/'conform.json')['stereo']==sha(AUDIO)
data={o['role']:o for o in meta['films']}
stills=meta['stills']
assert len(data)==3 and len(stills)==2
rows=[]
for k,tag in [('phone','社媒发布'),('uhd','原生 4K'),('mezzanine','剪辑母版')]:
    spec=SPECS[k];q=data[k];f=Path(q['path']);assert sha(f)==q['sha256']
    verify_basic(f,spec)
    size=f"{f.stat().st_size/1e6:,.1f} MB"
    codec='H.264 High · AAC' if k!='mezzanine' else 'ProRes 422 HQ · PCM 24 位'
    res=f"{spec['width']} × {spec['height']}"
    rows.append(f"| [{tag}]({f.as_posix()}) | {res} | {codec} | {size} | {q['lufs']:.1f} LUFS |")
for m in stills:assert sha(m['path'])==m['sha256']
lines=Path('master/SHA256.txt').read_text(encoding='utf8').splitlines()
assert len(lines)==5
for line in lines:
    check,name=line.split('  ',1)
    assert sha(Path('master')/name)==check
notes=f"""# 灯别灭 · KEEP IT ON

[直接播放]({data['phone']['path']})　[查看 4K]({data['uhd']['path']})　[剪辑母版]({data['mezzanine']['path']})

夜班巡逻员以为货箱边有根松动的电缆。他绕过去看，那里什么都没有。

## 成片

10.000 秒，9∶16，24 帧/秒，BT.709，48 kHz 立体声。全片无对白、字幕、配乐和水印。

| 文件 | 画幅 | 编码 | 大小 | 综合响度 |
| --- | --- | --- | --- | --- |
{chr(10).join(rows)}

[封面一 · 07 号货箱]({stills[0]['path']})　[封面二 · 门框]({stills[1]['path']})　[六张关键帧，含结尾](分镜/KEEP_IT_ON_关键帧.jpg)

两张封面都是正式调色帧，2160 × 3840，无叠字。建议先用 07 号货箱，保留正脸的惊吓。

## 检查记录

- 全片 240 帧。原生 4K 光线追踪渲染 198 帧。第 175–210 帧为手电故障的黑屏。第 211 帧直接亮出正脸。第 235–240 帧黑屏静音。
- 三个成片均已完整解码并检查尺寸、帧时间戳、画面重复、黑帧位置、双声道同步、响度和峰值。
- [文件校验值](master/SHA256.txt)　[手机端检查](review/KEEP_4K/phone/delivery.json)　[4K 检查](review/KEEP_4K/uhd/delivery.json)　[母版检查](review/KEEP_4K/mezzanine/delivery.json)

## 工程

[Blender 工程](project/KEEP_IT_ON_Release.blend)　[完整声轨](edit/KEEP_IT_ON.wav)　[声音分轨](edit/stems)　[拍摄稿](剧本.md)　[最初样片](样片/KEEP_IT_ON_preview01.mp4)

Blender {scene['blender']}。贴图已打包。时间轴从第 1 帧开始，事件位置已标记。声轨从第 1 帧对齐，单独保存。后期调色、颗粒和合成由本地脚本完成。重做时可参考[制作记录](src/制作记录.md)。
"""
(ROOT/'成片说明.md').write_text(notes,encoding='utf8')
print('Release verified',len(lines),'files; notes written.')

