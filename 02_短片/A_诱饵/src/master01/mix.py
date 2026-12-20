"""FETCH. 24 fps stereo mix from local sound design stems. All times from frame 1."""
import numpy as np,soundfile as sf,scipy.signal as sg,os,subprocess,json,math
from pathlib import Path
os.chdir(Path(__file__).resolve().parents[2])
folder=Path('edit/master01');folder.mkdir(exist_ok=True)
report=Path('review/master01')
S=48000;N=10*S
rng=np.random.default_rng(719126);U=rng.uniform
TAU=2*np.pi
def grid(d):return np.arange(round(S*d))/S
def frame(f):return (f-1)/24.
def band(x,l,h,order=2):
    return sg.sosfilt(sg.butter(order,[l,h],fs=S,btype='bandpass',output='sos'),x,axis=0)
def peak(x):return np.max(np.abs(x))
def rms(x):return np.sqrt(np.mean(x**2)+1e-16)
def unit(x):return x/rms(x)
def air(t,l,h):return unit(band(rng.standard_normal(len(t)),l,h))
def cyc(fr):return np.cumsum(fr)/S
def envelope(t,a,d):return -np.expm1(-t/a)*np.exp(-t/d)
def gate(t,points):return np.interp(t,*zip(*points))
def wav(name):
    y,s=sf.read('edit/'+name+'.wav')
    assert len(y)==N and s==S and y.shape[1]==2
    return y
def bus():return np.zeros((N,2))
send=bus()
def place(wave,t0,signal,gain,pan,wet=0.):
    p=np.clip(pan,-.96,.96)
    start=round(t0*S)
    for chan,side in enumerate((-1.,1.)):
        a=start+max(round(-p*side*.00049*S),0)
        b=min(N,a+len(signal))
        if b<=a or a<0:raise ValueError((a,b))
        w=signal[:b-a]*gain*np.sqrt(1.+side*p)
        wave[a:b,chan]+=w
        send[a:b,chan]+=w*wet
def drop(t,fr,rise,tail):
    # Short damped resonances chirp upward as the air cavity collapses.
    y=np.sin(TAU*cyc(fr*(1.+rise*(-np.expm1(-t/(tail*.53))))))
    return (.87*y+.24*air(t,540,6820))*envelope(t,.00031,tail)
def water_impact(t0,power,pan):
    t=grid(.241)
    curve=envelope(t,.0024,.031)
    splash=.44*air(t,440,1180)+.67*air(t,2070,5320)+.37*air(t,4730,12380)
    splash*=curve*np.clip(.94+.21*air(t,41,139),.06,1.96)
    place(water,t0,splash,.054*power,pan,.31)
    for j in range(39):
        off=.0018+U(.002,.15)**1.33*1.98
        t=grid(.051)
        fr=U(792,4608)
        d=U(.0016,.0062)
        dt=drop(t,fr,U(.25,1.28),d)
        place(water,t0+off,dt,U(.009,.037)*power*np.exp(-off*7.4),pan+U(-.21,.21),.37)
water=bus()
events=[(99.32,.65,-.59),(100.90,1.28,-.34),(103.27,.74,-.24),(105.77,1.,.39),(111.26,.83,.11),(112.45,.9,.48),(114.43,.64,.32),(118.92,.7,.62)]
for f,am,pan in events:water_impact(frame(f),am,pan)

# The first catch in the throat is almost inaudible in the gap before the reveal.
detail=bus()
def rasp(t0,dur,gain,pan):
    t=grid(dur)
    x=t/dur
    # Two crests of pressure, the second falls apart. Reduced periodicity at the tail.
    shape=gate(x,[(0,0),(.038,.055),(.078,.87),(.187,.76),(.268,1.),(.46,.49),(.53,.62),(.668,.46),(.749,.615),(.912,.282),(1,.05)])
    pressure=gate(x,[(0,.4),(.085,1.),(.166,.82),(.244,1.02),(.496,.49),(.615,.72),(.808,.31),(1,.017)])
    base=42.+42.*pressure+air(t,4,15)*7.8+air(t,12,183)*5.39
    glottal=cyc(base)
    irregular=cyc(1.48*base+air(t,20,113)*16.1)
    flood=np.exp(-8.52*np.remainder(glottal,1.))
    flood+=.68*np.exp(-6.72*np.remainder(irregular,1.))
    flood*=np.clip(.92+air(t,8,43)*.39,.25,1.47)
    pulse=flood*(.85+air(t,31,498)*.406)
    # A turbulent hiss filtered by the ridges of the upper jaw.
    turbulent=.69*air(t,200,648)+.51*air(t,632,2032)+.38*air(t,1970,5860)+.16*air(t,4780,11790)
    valve=np.tanh(.71*unit(band(pulse,121,490))+.44*unit(band(pulse,490,1610))+.21*unit(band(pulse,1470,3100)))
    wind=turbulent*(.36+.964*flood)
    narrow=np.sin(TAU*cyc(249.+pressure*319.+73.*air(t,11,81)+29.*air(t,193,683)))
    upper=np.sin(TAU*cyc(510.+pressure*671.+131.*air(t,8,58)+64.*air(t,160,841)))
    tension=(.46*narrow+.26*upper)*pressure*(.52+.314*valve)
    y=.7*wind+.52*valve+tension
    y+=.28*unit(band(np.tanh(y*1.53),1170,3140))+.08*unit(band(y,3910,7190))
    y*=shape
    place(detail,t0,y,gain,pan,.188)
    for s in [-1,1]:
        t=grid(dur)
        trail=.39*air(t,477,1640)+.44*air(t,2020,7419)
        place(detail,t0+U(.0012,.005),trail*shape*(.474+flood),gain*.43,.65*s,.142)
rasp(8.708,1.14,.109,-.029)
for f,level,pan in [(208.17,.009,-.29),(209.71,.005,-.13),(211.82,.011,.13),(213.36,.069,-.39),(214.41,.037,.31),(218.83,.061,-.18),(225.06,.049,.23),(227.96,.039,.21),(231.09,.043,-.19)]:
    for j in range(7):
        t=grid(.089)
        fr=U(274,997)
        y=drop(t,fr,U(.48,1.89),U(.0021,.0126))+.23*air(t,1846,7258)*envelope(t,.002,.0068)
        place(detail,frame(f)+U(0,.057),y,level*U(.34,1.14),pan+U(-.19,.19),.13)

def throat(t0):
    t=grid(1.17)
    u=t/1.17
    shape=gate(u,[(0,0),(.034,.1),(.075,.49),(.16,.91),(.253,.73),(.39,.88),(.64,.53),(.737,.64),(.856,.41),(.99,.14),(1,0)])
    # Uneven, decelerating folds. Couple the upper partials loosely to the breath.
    speed=gate(u,[(0,1.07),(.076,1.42),(.31,1.28),(.49,1.),(.658,1.09),(.894,.72),(1,.5)])
    f=108.*speed+air(t,2,23)*11.8+air(t,31,260)*8.
    p=TAU*cyc(f)
    g=np.sin(p)+.67*np.cos(p*1.46+.088*air(t,16,260))+.54*np.sin(TAU*cyc(.782*f+13.*air(t,7,18)))
    texture=.47*air(t,191,616)+.46*air(t,420,1698)+.43*air(t,2170,4019)
    growl=np.tanh(.98*g+.64*texture+.43*np.cos(p*3.+.41*texture))
    hiss=.201*air(t,1420,5108)+.36*air(t,498,1246)
    tone=growl*.65+.23*unit(band(growl,243,530))+.28*unit(band(growl,643,1200))
    y=(tone+(.51+.297*growl)*hiss)
    place(detail,t0,y*shape,.163,.045,.26)
    for side in [-.72,.72]:
        v=air(t,343,1546)*.5+air(t,1449,4190)*.28+air(t,3890,9680)*.25
        place(detail,t0+U(.003,.012),v*shape*(1.+.11*air(t,9,63)),.048,side,.073)
throat(8.765)


# Early reflections use the same scales as the box corridor.
reflections=bus()
for i in range(2):
    t=grid(.87)
    ir=np.zeros_like(t)
    for delay,level in [(.016,.45),(.024,-.27),(.049,.34),(.059,-.18),(.089,.21),(.132,-.14),(.166,.097)]:
        ir[round((delay+U(-.003,.003))*S)]=level
    ir+=air(t,383,7651)*np.exp(-t/.162)*.014*gate(t,[(0,0),(.026,0),(.084,1.)])
    reflections[:,i]=sg.fftconvolve(.69*send[:,i]+.37*send[:,1-i],band(ir,164,7019),'full')[:N]
for stem,x in [('water',water),('breach',detail),('reflections',reflections)]:
    sf.write(folder/(stem+'.wav'),x,S,subtype='FLOAT')
t=grid(10.)
# Preserve the call and response, including the first impact, knock-back and final two chirps.
master=wav('air')*.812+wav('boots')*.993+wav('helmet')*1.097+wav('lure')+wav('hunt')*1.048+wav('room')*.711
low=sg.sosfilt(sg.butter(2,157,fs=S,output='sos'),wav('last'),axis=0)
master+=wav('last')*.659+.277*low+water*.98+detail+reflections
master=band(master,28,17700)
orig=gate(t,[(0,0),(.027,1),(7.6,.98),(8.27,.902),(8.687,.643),(8.744,1),(9.731,1),(9.750,0),(10.,0)])
master*=orig[:,None]
render=np.tanh(master*1.33)*.874
def ebu(path):
    args=['ffmpeg','-nostdin','-hide_banner','-nostats','-i',str(path),'-vn','-af','loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json','-f','null','-']
    log=subprocess.run(args,check=True,capture_output=True).stderr.decode('utf8',errors='replace')
    d=json.loads(log[log.rindex('{'):log.rindex('}')+1])
    return {k:float(v) for k,v in d.items() if k.startswith('input_')}
pre=folder/'premaster.wav'
sf.write(pre,render,S,subtype='FLOAT')
meas=ebu(pre)
gain_db=min(-16.-meas['input_i'],-1.95-meas['input_tp'])
render*=10**(gain_db/20.)
dest=folder/'FETCH_film_mix.wav'
sf.write(dest,render,S,subtype='PCM_24')
mix,rate=sf.read(dest)
m=ebu(dest)
print('gain',gain_db,m)
assert abs(m['input_i']+16)<.8 and m['input_tp']<=-1.8
assert len(mix)==480000 and np.max(abs(mix[468000:]))==0.
audit=dict(rate=rate,samples=len(mix),measured=m,before=meas,gain_db=gain_db,stereo_correlation=float(np.corrcoef(mix.T)[0,1]),
           deck_contact_frames=[x[0] for x in events],silence_from_sample=468000,
           chirps=[79,86,101,108,124,131,146,154,168,175,190,197])
(report/'audio.json').write_text(json.dumps(audit,indent=2))

