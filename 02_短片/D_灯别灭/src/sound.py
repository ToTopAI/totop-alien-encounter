"""KEEP IT ON — frame-locked Foley and chamber response, 48 kHz. No dialogue or music."""
import numpy as np,scipy.signal as sg,soundfile as sf
from pathlib import Path
import json,os,sys,subprocess
ROOT=Path(__file__).resolve().parents[1]
os.chdir(ROOT)
rng=np.random.default_rng(1227);U=rng.uniform
S=48000;N=10*S;TAU=2*np.pi
def frame(f):return (f-1)/24.
def grid(d):return np.arange(round(S*d))/S
def gate(t,points):return np.interp(t,*zip(*points))
def band(x,l,h,order=2):
    return sg.sosfilt(sg.butter(order,[l,h],fs=S,btype='bandpass',output='sos'),x,axis=0)
def rms(x):return np.sqrt(np.mean(x**2)+1.e-16)
def air(t,l,h):
    x=band(rng.standard_normal(len(t)),l,h)
    return x/rms(x)
def phase(hz):return TAU*np.cumsum(hz)/S
def env(t,a,d):return -np.expm1(-t/a)*np.exp(-t/d)
def stereo():return np.zeros((N,2))
def source(n):
    x,s=sf.read('edit/sources/'+n+'.wav');assert s==S and len(x)==N
    return x
wet=stereo()
def lay(bus,start,wave,gain,pan=0.,send=.0):
    for j,ear in enumerate([-1,1]):
        a=round(S*(start+max(0,-pan*ear*.00049)));b=min(N,a+len(wave))
        if a>=N:continue
        p=wave[:b-a]*gain*np.sqrt(1+pan*ear)
        bus[a:b,j]+=p
        wet[a:b,j]+=p*send
def modal(t,tones,jitter=.02):
    x=np.zeros_like(t)
    for hz,amp,decay in tones:
        p=TAU*hz*U(1-jitter,1+jitter)*t+U(0,4)
        x+=amp*np.cos(p)*env(t,U(.00051,.00159),decay)
    return x
deck=stereo();cloth=stereo();room=stereo();tail=stereo();light=stereo();breath=stereo();hit=stereo()
t=grid(10)
# Engines three decks below, thin wind through the pressure vents.
room=source('air')*.195
fan=air(t,33,174)*.0068+air(t,242,419)*.00227+air(t,981,3960)*.00169
fan*=.87+.056*air(t,.1,1.1)+.12*np.cos(TAU*t*.243)
rpm=phase(51.4+.14*np.sin(t*3.76)+.07*air(t,1.42,9.24))
fan+=.0046*np.cos(rpm)+.0019*np.cos(rpm*2.013)+.00116*np.cos(rpm*4.06+.47)
for j in range(2):room[:,j]+=fan+.00324*air(t,116,477)+.0012*air(t,1459,5404)
# Twin contacts for each boot, individual kick, grit and a quieter flexing deck-plate tail.
def friction(t,length):
    w=air(t,194,824)*.5+air(t,956,2462)*.39+air(t,2159,6890)*.264
    w*=np.clip(.78+.331*air(t,14,43)+.11*air(t,75,125),0,2.)
    return w*np.maximum(0.,np.sin(np.pi*np.minimum(1.,t/length)))**1.6
def step(f,v,pan,stopped=False):
    base=frame(f)
    t=grid(.522)
    basepitch=U(.94,1.04)
    heel=modal(t,[(63*basepitch,1.06,.061),(86,.83,.080),(142,.61,.062),(197.8,.321,.067),(272,.083,.119),(317,.077,.104),(682,.046,.145),(1269,.019,.105),(931,.023,.167)])
    thud=np.sin(phase(57*basepitch+77*np.exp(-t/.016)))*env(t,.004,.051)
    heel+=thud*1.08+.92*air(t,48,291)*env(t,.0016,.032)+.412*air(t,238,1056)*env(t,.00071,.0194)
    heel+=.287*air(t,1486,3790)*env(t,.00034,.0095)+.146*air(t,3769,8445)*env(t,.00043,.0051)
    lay(deck,base,heel,v*.082,pan,.67)
    toe=.39*air(t,167,627)*env(t,.003,.033)+.54*air(t,623,3197)*env(t,.0018,.014)
    toe+=modal(t,[(118,.47,.067),(231,.427,.037),(570,.21,.039),(1218,.114,.073),(2387,.083,.029)])
    lay(deck,base+U(.043,.069),toe,v*.061,pan*1.24,.62)
    lay(deck,base-U(.062,.096),friction(t,U(.16,.234)),v*.0143,pan,.31)
    if not stopped:lay(cloth,base+.141,friction(t,U(.186,.284)),v*.0147,-pan,.13)
    for _ in range(9):
        t=grid(.052)
        grit=(air(t,1250,4600)+air(t,4200,9700)*.46)*env(t,.00054,U(.0012,.0087))
        lay(deck,base+U(.002,.113),grit,v*U(.0019,.0105),pan+U(-.19,.19),.29)
steps=[(4,.91,-.15),(17.25,.94,.151),(30.5,1.04,-.168),(43.75,.592,.133),(57,.945,-.148),(70.25,.997,.139),(83.45,.46,-.179),(96,.19,.051),(124,.39,-.13),(136.4,.67,.126),(149.75,.813,-.116),(163,.896,.126),(175.44,.605,-.123)]
for f,v,p in steps:step(f,v,p,f in (83.45,96,175.44))
for f,v,p in [(37.55,.0111,-.212),(53.1,.0094,.087),(78.42,.0134,-.12),(90.7,.0128,.26),(96.5,.0093,.16),(120,.0142,-.32),(128.51,.016,-.147),(139,.0076,.318),(162.7,.0101,.18),(171.4,.0094,-.228),(176.1,.0195,-.319),(183.67,.0071,.188),(194.98,.0141,-.19)]:
    d=U(.152,.333);t=grid(d)
    lay(cloth,frame(f),friction(t,d),v,p,.148)
# A tiny chitin ticking noise, low scraping across the metal. No accent when the fingers go by.
for j,o in enumerate([0,.0482,.09,.125,.161,.192,.227,.253,.304,.354]):
    t=grid(.113)
    tick=modal(t,[(311,.52,.019),(1245,.28,.016),(2485,.226,.011),(801,.16,.012)],.186)
    tick+=air(t,456,3729)*env(t,.000351,.0076)
    lay(tail,frame(23)+o,tick,.021*(.315+np.sin(j*np.pi/10)),.36-.054*j,.474)
t=grid(.481)
sw=gate(t,[(0,0),(.06,.3),(.218,.85),(.283,1.),(.357,.594),(.447,0.)])
slide=.64*air(t,161,518)+air(t,712,2386)*.627+air(t,1461,6410)*.43
slide+=.46*np.cos(phase(1076.+526*np.cos(t*10)+air(t,5,16)*88.4))
slide*=sw*(.81+.18*np.cos(t*144)+.071*air(t,7,24))
for p,d in [(.33,-1),(-.158,1)]:lay(tail,frame(21.7),slide*np.clip(.5+d*(t-.222)/.427,.0,1.),.035,p,.682)

# Focused breath, exhale after checking an empty pocket. No sprint or early panting.
def exhale(f,d,amp,inhale=False):
    t=grid(d);q=t/d
    a=air(t,180,452);b=air(t,605,1187);c=air(t,1789,5251);h=air(t,2069,7363)
    phases=gate(q,[(0,0),(.11,.52),(.29,1.),(.51,.755),(.78,.426),(.94,.05),(1.,0)])
    phases*=1.+air(t,4,13)*.109+air(t,26,58)*.057
    airy=.47*a+.341*b+.25*c+.109*h
    airy+= .211*np.cos(phase(133.-45.*q+8.1*air(t,3.2,17.2)))*gate(q,[(0,0),(.16,1),(.53,.48),(.79,0)])
    if inhale:airy=.396*a+.26*b+.42*c+.215*h;phases=phases[::-1]
    lay(breath,frame(f),phases*airy,amp,-.047,.182)
for e in [(3.7,.709,.0127,True),(26.3,.746,.0158),(59.1,.869,.021,True),(102.18,.817,.031),(139.21,.704,.0186,True),(167.01,.43,.024),(182.3,.54,.0197,True),(213.38,.237,.051,True)]:exhale(*e)
# Physical switch body. Spring, ratchet and release are separate events.
def click(f,pitch,v):
    p=-.177;start=frame(f)
    for k,a in enumerate([0,.0081,.062,.079]):
        t=grid(.107)
        mode=[(224,.59,.019),(458,.45,.015),(1023,.313,.011),(1902,.231,.0073),(3032,.143,.006),(5876,.106,.0033)]
        hard=modal(t,[(fr*pitch*(1+.091*k),m,length) for fr,m,length in mode],.078)
        hard+=air(t,1280,5342)*env(t,.000136,.00311)+air(t,4817,11640)*env(t,.00021,.0016)*.77
        lay(light,start+a,hard,v*[.11,.043,.069,.0376][k],p,.278)
    t=grid(.168);lay(light,start-.052,friction(t,.157),.0148,p,.093)
click(179,1.,1.11);click(190,.942,1.17)
t=grid(.272)
palm=modal(t,[(91,.8,.056),(182,.471,.042),(376,.391,.063),(465,.273,.032),(896,.098,.057),(2073,.069,.041)],.11)
palm+=air(t,128,865)*env(t,.00054,.0224)+.516*air(t,1519,4812)*env(t,.0007,.014)+.241*air(t,4800,12184)*env(t,.0004,.006)
lay(light,frame(198),palm,.146,-.065,.349)
lay(light,frame(198)-.088,friction(t,.131),.041,.193,.133)
lay(light,frame(198)+.026,modal(t,[(219,.81,.024),(665,.69,.037),(1864,.48,.031)]),.033,-.12,.24)
# Faint contact bounce at failure, instant current return on 211. No monster cue before 211.
for f,v in [(164.6,.0284),(168.63,.026),(173.64,.044),(211,.079)]:
    t=grid(.091)
    static=air(t,1090,7140)*env(t,.00031,.0061)+.323*np.sin(phase(3508*np.exp(-t/.008)))*env(t,.001,.009)
    lay(light,frame(f),static,v,-.187,.211)
# Re-perform the last creature vocal with linked subharmonic resonance, chitin and a sharp inhalation.
def delayed(x,seconds):
    d=round(seconds*S);return np.vstack([np.zeros((d,2)),x[:-d]])
last=source('last');breach=source('breach')
hit+=delayed(breach,.067)*.485+delayed(last,.071)*.78
t=grid(1.04)
shape=gate(t,[(0,0),(.032,.052),(.078,.55),(.156,1.),(.32,.76),(.434,.88),(.69,.47),(.792,.616),(.97,.42),(1.04,.26)])
base=79.6+21*np.sin(t*4.66)+air(t,3.6,23)*5.61
phase0=phase(base)
voiced=np.tanh(np.sin(phase0)+np.cos(phase0*2.029+.23*air(t,5,57))+.76*np.sin(phase0*2.85)+.24*air(t,400,2431))
strain=air(t,1360,4880)*(.49+.44*np.sin(phase0*.696))+.427*air(t,296,1180)
lay(hit,frame(212.15),shape*(.83*voiced+.293*strain),.138,.036,.29)
# Slow, irregular glottal flutter over a rising rasp. Warm, pitched upper resonances on phone speakers.
pulse=phase(24.6+8.2*np.sin(6.42*t+.64)+air(t,5,25)*2.341)
beat=(.52+.48*np.tanh(2.89*np.sin(pulse+.21*np.sin(2*pulse))))**.89
base2=phase(87.+39.*np.sin(3.951*t+.38)+air(t,2,33)*7.4)
buzz=np.tanh(1.04*np.sin(base2)+.84*np.sin(base2*1.997)+.56*np.sin(base2*3.021+np.sin(pulse))+.64*np.sin(base2*5.39)+.25*air(t,335,1377))
buzz=.52*buzz+.71*band(buzz,212,830)+.21*band(buzz,821,1895)
buzz+=.135*air(t,276,551)+.075*air(t,914,2705)
lay(hit,frame(211.95),buzz*(.31+beat)*shape,.221,.036,.26)
t=grid(.177)
lay(hit,frame(215.57),np.sin(phase(41+88*np.exp(-t/.017)))*env(t,.004,.084),.194,-.062,.347)
t=grid(10)
hit*=gate(t,[(0,0),(8.762,0),(8.793,.18),(8.831,1.),(10.,1.)])[:,None]
# Corridor reverb. Retain a short reflected high-frequency tail around the switch.
reverb=stereo()
for ch in range(2):
    u=grid(.965);imp=np.zeros_like(u)
    for dt,v in [(.0123,.443),(.0189,-.21),(.027,.24),(.0422,.298),(.057,-.222),(.095,.168),(.127,-.113),(.161,.072)]:
        imp[round((dt+U(-.0027,.0021))*S)]=v
    imp+=air(u,163,4903)*np.exp(-u/.191)*.0119*gate(u,[(0,0),(.021,0),(.065,1.)])
    reverb[:,ch]=sg.fftconvolve(.735*wet[:,ch]+.365*wet[:,1-ch],band(imp,127,7518),'full')[:N]
room*=gate(t,[(0,1.),(2.,.986),(4.,.814),(6.,.92),(7.24,.79),(7.44,.418),(8.18,.273),(8.308,.064),(8.417,0),(8.758,0),(8.881,.54)])[:,None]
stems={'patrol':deck*.827,'suit':cloth,'ship':room,'retreat':tail,'switch':light*.846,'breath':breath,'growl':hit,'hull':reverb*.712}
mix=stereo()
for name,x in stems.items():
    mix+=x
    sf.write('edit/stems/'+name+'.wav',x,S,subtype='FLOAT')
    print(name,round(np.abs(x).max(),3),round(rms(x),5))
mix=band(mix,29,17966)
mix*=gate(t,[(0,0),(.026,1),(8.31,1.),(8.43,0.),(8.749995,0.),(8.75071,1.),(9.741,1.),(9.75,0.),(10.,0)])[:,None]
def ebu(path):
    args=['ffmpeg','-nostdin','-hide_banner','-nostats','-i',str(path),'-vn','-af','loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json','-f','null','-']
    log=subprocess.run(args,check=True,capture_output=True).stderr.decode('utf8',errors='replace')
    d=json.loads(log[log.rindex('{'):log.rindex('}')+1])
    return {k:float(v) for k,v in d.items() if k.startswith('input_')}
pre=Path('edit/pre.wav')
for drive in [1.42,1.65,1.89,2.06,2.32,2.63,3.1,3.45,4.0]:
    master=.911*np.tanh(mix*drive)
    sf.write(pre,master,S,subtype='FLOAT')
    meas=ebu(pre)
    db=min(-16.-meas['input_i'],-2.-meas['input_tp'])
    if meas['input_i']+db>=-16.18:break
dest=Path('edit/KEEP_IT_ON.wav')
sf.write(dest,master*10**(db/20),S,subtype='PCM_24')
y,sr=sf.read(dest);m=ebu(dest)
print('Drive',drive,'Gain',db,'Meters',m)
assert sr==48000 and y.shape==(480000,2) and np.max(np.abs(y[468000:]))==0. and np.max(np.abs(y[405000:420000]))==0.
audit=dict(rate=sr,samples=len(y),drive=drive,measured=m,before=meas,gain_db=db,stereo_correlation=float(np.corrcoef(y.T)[0,1]),switch_frames=[179,190],palmslap=198,restore=211,vocal=212.15,boots=[e[0] for e in steps],silence=235)
Path('review/sound.json').write_text(json.dumps(audit,indent=2))

