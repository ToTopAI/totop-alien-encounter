"""Validate rendered deliverables, frame counts, existing audio and review references."""
from pathlib import Path
import json,sys,hashlib,subprocess,re
import numpy as np,cv2 as cv
root=Path(__file__).resolve().parents[2]
report=root/'review'/'v03'
out=root/'样片'
tests=out/'V03_造型试验'
def sound(path):
    cmd=['ffmpeg','-nostdin','-v','error','-i',str(path),'-vn','-acodec','copy','-f','adts','-']
    return hashlib.sha256(subprocess.check_output(cmd)).hexdigest()
orig=out/'FETCH_样片_v02B.mp4';current=out/'FETCH_样片_v03.mp4'
assert sound(orig)==sound(current),'unexpected audio change'
def frames(path,n):
    stream=cv.VideoCapture(str(path));count=0;blacks=[];dups=[];old=None;diffs=[]
    while True:
        ok,p=stream.read()
        if not ok:break
        count+=1
        assert p.shape==(960,540,3)
        if p.max()<=4:blacks.append(count)
        gray=cv.cvtColor(cv.resize(p,(135,240),interpolation=cv.INTER_AREA),cv.COLOR_BGR2GRAY)
        if old is not None:
            err=float(cv.absdiff(old,gray).mean())
            if err<.001:dups.append(count)
            diffs.append([count,round(err,3)])
        old=gray
    stream.release()
    assert count==n
    if n==240:
        assert blacks==list(range(235,241)),blacks
        assert not any(k<=234 for k in dups)
    if n==72:assert not blacks and not dups
    return dict(total=count,blacks=blacks,repeated=dups,frame_change=diffs)
data={'clip':frames(current,240),'focus':frames(tests/'09_手和怪物.mp4',72),'same_audio_as_v02b':True,'audio_aac_hash':sound(current)}
for p in (report/'validation.json',report/'preview_v03_validation.json',report/'focus'/'validation.json'):
    assert json.loads(p.read_text('utf8'))['passed'],str(p)
assert not json.loads((report/'rig_audit.json').read_text('utf8'))['problems']
gap=json.loads((report/'release.json').read_text('utf8'))
data['min_gap_after_release_mm']=float(min(min(row['finger_gaps_mm']) for frame,row in gap.items() if float(frame)>89))
assert data['min_gap_after_release_mm']>0
for link in re.findall(r'\]\(([^)]+)\)',(root/'样片说明_v03.md').read_text('utf-8-sig')):
    if link.endswith('sha256.txt') or link.endswith('delivery.json'):continue
    assert (root/link).is_file(),link
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert digest(current)==digest(root/'edit'/'candidate_v03.mp4')
assert digest(tests/'09_手和怪物.mp4')==digest(root/'edit'/'focus_v03.mp4')
checks=[current,tests/'09_手和怪物.mp4',tests/'10_同帧对照.png',tests/'11_概念图与样片.png',root/'project'/'FETCH_v03.blend',root/'edit'/'FETCH_mix.wav']
(report/'sha256.txt').write_text(''.join(digest(p)+'  '+p.relative_to(root).as_posix()+'\n' for p in checks),encoding='utf8')
(report/'delivery.json').write_text(json.dumps(data,indent=2),encoding='utf8')
print('OK',data['clip']['total'],data['clip']['blacks'],data['focus']['total'],data['min_gap_after_release_mm'],data['same_audio_as_v02b'])

