"""Encode and verify from the 16-bit show sequence. Candidates remain separate from masters."""
import subprocess as sub,sys,os,hashlib,json,argparse,time,tempfile
from pathlib import Path
from fractions import Fraction
from finish import W,H,TAKE,dark,ROOT,DEST,REF,REV,NEG,source_sig,current
AUDIO=Path("edit/KEEP_IT_ON.wav")
OUT=Path('edit/checks')
SPECS={
'phone':dict(file='KEEP_IT_ON_1080x1920.mp4',width=1080,height=1920,pixel='yuv420p',codec='h264',sound='aac',rate='31M',buf='40M',level='4.1',crf='14'),
'uhd':dict(file='KEEP_IT_ON_4K.mp4',width=2160,height=3840,pixel='yuv420p',codec='h264',sound='aac',rate='135M',buf='185M',level='5.1',crf='14'),
'mezzanine':dict(file='KEEP_IT_ON_4K_ProRes422HQ.mov',width=2160,height=3840,pixel='yuv422p10le',codec='prores',sound='pcm_s24le')}
if W<2160:
    OUT=Path('样片')
    SPECS={'preview':dict(file=f'KEEP_IT_ON_{TAKE}.mp4',width=W,height=H,pixel='yuv420p',codec='h264',sound='aac',rate='14M',buf='20M',level='4.1',crf='13')}
def sha(p):
    with Path(p).open('rb') as fp:return hashlib.file_digest(fp,'sha256').hexdigest()
def dump(f,obj):
    f.parent.mkdir(parents=True,exist_ok=True)
    f.write_text(json.dumps(obj,indent=2,ensure_ascii=False),encoding='utf8')
def probe(f):
    return json.loads(sub.run(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(f)],check=True,capture_output=True).stdout)
def scale(spec):
    return (f"format=gbrp16le,zscale=w={spec['width']}:h={spec['height']}:filter=lanczos:"
            "matrixin=gbr:matrix=709:rangein=full:range=limited:dither=error_diffusion,"
            f"format={spec['pixel']},setsar=1,setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709")
def command(tag,src,dest,limit=None):
    spec=SPECS[tag]
    cmd=['ffmpeg','-nostdin','-hide_banner','-loglevel','warning','-nostats','-xerror','-y',
         '-thread_queue_size','3','-framerate','24','-start_number','1','-i',str(src/'%04d.tif'),
         '-i',str(AUDIO),'-map','0:v:0','-map','1:a:0','-map_metadata','-1','-map_chapters','-1',
         '-filter_threads','5','-vf',scale(spec),
         '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv',
         '-fps_mode','passthrough','-video_track_timescale','24000',
         '-metadata','title=KEEP IT ON','-metadata:s:a:0','language=und']
    if limit:cmd+=['-t',str(limit/24.)]
    if tag=='mezzanine':
        cmd+=['-c:v','prores_ks','-profile:v','3','-vendor','apl0','-pix_fmt','yuv422p10le',
              '-threads:v','7','-c:a','pcm_s24le','-ar','48000','-ac','2','-movflags','+faststart+write_colr']
    else:
        cmd+=['-c:v','libx264','-preset','slow','-pix_fmt','yuv420p','-profile:v','high','-level:v',spec['level'],
              '-threads:v','8','-refs','4','-g','48','-keyint_min','12','-crf',spec['crf'],
              '-maxrate',spec['rate'],'-bufsize',spec['buf'],
              '-x264-params','aq-mode=3:aq-strength=0.92:deblock=-1,-1:rc-lookahead=36',
              '-c:a','aac','-b:a','320k','-ar','48000','-ac','2','-movflags','+faststart+write_colr']
    return cmd+[str(dest)]
def verify_basic(f,spec,num=240):
    data=probe(f)
    assert len(data['streams'])==2
    v,a=data['streams']
    assert int(v['nb_frames'])==num and Fraction(v['r_frame_rate'])==24 and Fraction(v['avg_frame_rate'])==24
    assert (v['width'],v['height'])==(spec['width'],spec['height'])
    assert v['codec_name']==spec['codec'] and v['pix_fmt']==spec['pixel']
    assert a['codec_name']==spec['sound'] and a['sample_rate']=='48000' and a['channels']==2
    assert v.get('color_space')==v.get('color_transfer')==v.get('color_primaries')=='bt709'
    assert v['sample_aspect_ratio']=='1:1'
    assert v['display_aspect_ratio']=='9:16'
    if v["codec_name"]=="prores":assert str(v['profile']) in ('3','HQ') and v['codec_tag_string']=='apch'
    else:assert str(v['profile']) in ('100','High')
    assert abs(float(v['duration'])-num/24.)<.0001
    assert abs(float(a['duration'])-num/24.)<.002
    assert abs(float(data['format']['duration'])-num/24.)<.002
    return data
def preflight():
    a=probe(AUDIO)['streams'][0]
    assert a['sample_rate']=='48000' and a['channels']==2 and a['duration_ts']==480000 and a['codec_name']=='pcm_s24le'
    images=sorted(p.name for p in DEST.glob('*.tif'))
    assert images==[f'{i:04d}.tif' for i in range(1,241)],'Need exactly 240 frames. Run finish.py --complete.'
    table=[]
    for n in range(1,241):
        assert current(n,source_sig(n)),('stale frame',n)
        p=DEST/f'{n:04d}.tif'
        h=sha(p)
        assert h==json.loads(p.with_suffix('.json').read_text())['sha256'],n
        table.append(h)
    lit=[x for k,x in enumerate(table,1) if not dark(k)]
    unlit=[x for k,x in enumerate(table,1) if dark(k)]
    assert len(set(lit))==198 and len(set(unlit))==1 and unlit[0] not in lit
    manifest=dict(grade=REV,stereo=sha(AUDIO),pictures=table)
    dump(REF/'conform.json',manifest)
    return sha(REF/'conform.json')
def encode(tags,src,out,report,limit=None):
    out.mkdir(parents=True,exist_ok=True)
    conform='test' if limit else preflight()
    for k in tags:
        tic=time.monotonic()
        spec=SPECS[k];dest=out/spec['file']
        folder=report/k
        logdest=folder/'encoding.json'
        tmp=dest.with_name('.candidate_'+dest.name)
        cmd=command(k,src,tmp,limit)
        record=dict(encoder=cmd,conform=conform)
        if dest.is_file() and logdest.exists() and limit is None:
            prev=json.loads(logdest.read_text())
            if prev.get('encoder')==cmd and prev.get('conform')==conform and prev.get('sha256')==sha(dest):
                verify_basic(dest,spec)
                print('VERIFIED EXISTING',k,flush=True)
                continue
        print('ENCODING',k,flush=True)
        dump(logdest,record)
        with (folder/'ffmpeg.log').open('wb') as log:
            sub.run(cmd,stdout=log,stderr=sub.STDOUT,check=True)
        data=verify_basic(tmp,spec,limit or 240)
        tmp.replace(dest)
        record.update(file=str(dest),sha256=sha(dest),seconds=round(time.monotonic()-tic,3),bytes=dest.stat().st_size)
        dump(logdest,record)
        dump(folder/'probe.json',probe(dest))
        print('ENCODED',k,record['seconds'],record['bytes'],record['sha256'][:16],flush=True)
def test(tags):
    out=Path('work/temp/codec_proof')
    out.mkdir(exist_ok=True,parents=True)
    frames=[23,106,137,211,218,235]
    with tempfile.TemporaryDirectory(dir=out,prefix='samples_') as temp:
        src=Path(temp)
        for i,n in enumerate(frames,1):os.link(DEST/f'{n:04d}.tif',src/f'{i:04d}.tif')
        encode(tags,src,out,out,len(frames))
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--proof',action='store_true')
    ap.add_argument('--only',nargs='+',choices=list(SPECS))
    o=ap.parse_args()
    tags=o.only or list(SPECS)
    if o.proof:test(tags)
    else:encode(tags,DEST,OUT,REF)

