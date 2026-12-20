"""FETCH • 48 kHz original stereo sound design. All cues derived from 24 fps picture.
A ventilator, two moving sets of footsteps, gloves, distressed breathing,
an electronic pager, four collision surfaces and a filtered animal exhale.
No external audio clips, no dialogue and no music.
"""
import numpy as np, soundfile as sf, scipy.signal as sg, subprocess, re, json
from pathlib import Path
import os
os.chdir(Path(__file__).resolve().parent.parent)
S=48000;T=10.;fps=24;N=int(T*S)
rng=np.random.default_rng(71)
U=rng.uniform
TAU=2*np.pi
def freq(t,f):return np.sin(TAU*t*f)
def grid(d):return np.arange(int(S*d))/S
def frame(i):return (i-1)/fps
def band(a,low=40,hi=17000,n=2):
    return sg.sosfilt(sg.butter(n,[low,hi],fs=S,btype='bandpass',output='sos'),a,axis=0)
def rms(x):return np.sqrt(np.mean(x*x)+1e-14)
def norm(x):return x/rms(x)
def air(t,lo,hi):return norm(band(rng.standard_normal(len(t)),lo,hi))
def shape(t,attack,decay):
    return (1-np.exp(-t/attack))*np.exp(-t/decay)
def glide(t,f0,f1,r):
    return np.sin(TAU*(t*f1+(f0-f1)*r*(-np.expm1(-t/r))))
def modul(t,g,w):return sum(np.sin(TAU*t*g*k+U(-3,3)) for k in [1,1.63,2.748])*w+1
def loose(t,f,width):
    return norm(air(t,max(22,f*(1.-width)),f*(1.+width)))
def chew(t,n):
    return np.sin(TAU*np.cumsum(n)/S)
def note(t,f):
    return np.sin(TAU*np.cumsum(f)/S)
def gate(t,xy):
    return np.interp(t,[p[0] for p in xy],[p[1] for p in xy])
tracks={s:np.zeros((N,2)) for s in ['air','boots','hunt','helmet','lure','last','room']}
send=np.zeros((N,2))
def place(bus,offset,wave,amp,pan=0,reverb=.25):
    wave=np.asarray(wave)
    p=np.clip(pan,-1,1)
    delay=int(np.round(p*S*.00049))
    a=int(S*offset)
    for c,(d,g) in enumerate([(max(0,delay),np.sqrt(1.-p)),(max(0,-delay),np.sqrt(1.+p))]):
        first=max(0,-a-d);last=min(len(wave),N-a-d)
        if last<=first:continue
        sig=wave[first:last]*amp*g
        section=slice(a+d+first,a+d+last)
        tracks[bus][section,c]+=sig
        send[section,c]+=sig*reverb
# enclosed ventilation, overhead thrumming and transformer rattle
t=grid(T)
roomtone=gate(t,[(0,1),(1.97,.84),(2.62,.65),(4.01,.6),(5.34,.875),(6.21,.485),(6.82,.42),(7.53,.25),(8.4,.047),(9.86,.1)])
for sign in [-1.,1.]:
    fan=air(t,44,159)*.027+air(t,260,950)*.009+air(t,1300,4150)*.003
    fan+=.014*freq(t,114+sign*.73)+.0041*freq(t,350+sign*.214)
    place('air',0,fan*roomtone*modul(t,.36,.108),1.,sign*.82,.15)
v=48.37+.21*np.sin(3.47*t)+.32*np.sin(7.76*t)
place('air',0,(note(t,v)+.58*note(t,2*v)+.27*note(t,v*3.4))*roomtone,.023,0,.23)
place('air',0,air(t,26,83)*roomtone,.032,.08,.21)
# steam escaping from sparse vents
def jet(t0,d,amp,pan):
    t=grid(d)
    env=np.sin(np.pi*t/d)**1.38
    sig=air(t,600,6700)*.35+air(t,370,1320)*.62+air(t,5600,11500)*.12+air(t,315,324)*.053
    place('air',t0,sig*env*modul(t,3.4,.113),amp,pan,.38)
jet(-.17,.753,.026,-.52);jet(.87,1.03,.047,.54);jet(1.79,.786,.04,-.69);jet(4.52,1.84,.036,.7)
def ring(dt,tones,hold=1,detune=1):
    x=np.zeros_like(dt)
    for f,w,r in tones:
        x+=w*shape(dt,.00025,hold*r)*np.sin(U(-3,3)+TAU*f*detune*dt)
    return x
def hit(t0,scale,pan=.0,metal=True,echo=.46):
    t=grid(.74)
    v=U(.9,1.12)
    x=glide(t,181*v,51*v,.024)*shape(t,.0016,.062)*.77
    x+=air(t,60,191)*shape(t,.0022,.071)*.421
    x+=air(t,189,812)*shape(t,.00069,.032)*.26
    x+=air(t,986,5400)*shape(t,.00087,.01)*.137
    x+=ring(t,[(88.5,.23,.083),(159.21,.131,.144),(323.2,.075,.12),(603,.041,.081),(998,.035,.046)],.987,U(.936,1.095))
    if metal:
        x+=ring(t,[(2180,.036,.063),(2980,.032,.067),(692.7,.067,.08),(459,.072,.082)],.75,v)
    place('boots',t0,x,scale,pan,echo)
    t=grid(.16)
    x=(air(t,230,3410)+.71*air(t,182,466))*shape(t,.0036,.043)*modul(t,37,.27)
    place('boots',t0+U(.02,.051),x,.073*scale,pan,.25)
def cloth(t0,d,amp,pan):
    t=grid(d)
    q=air(t,78,320)*.7+air(t,745,2021)*.47+air(t,1400,7900)*.26
    place('helmet',t0,q*np.sin(np.pi*t/d)**1.5*modul(t,13,.148),amp,pan,.12)
for j,f in enumerate([2,9.15,16.34,23.83,30.97,38.06,45.52,52.54,58.84]):
    p=(-1)**j*.207;t0=frame(f)
    hit(t0,U(.30,.425),p)
    cloth(t0-.081,.19,U(.023,.042),-p)
    hit(t0+.069,U(.034,.083),p,False,.61)
hit(frame(63),.23,-.4,True,.38)
cloth(2.28,.61,.071,-.33);cloth(2.602,.51,.069,-.23);cloth(3.31,.514,.081,-.37)
cloth(3.954,.482,.042,-.48);cloth(5.23,.461,.026,.198);cloth(6.29,.58,.04,.45)
cloth(7.078,.51,.014,.2);cloth(8.127,.554,.025,-.18)
# opponent. nails raking and multiple impacts on the deck arrive in clusters.
def clatter(t0,amp,pan):
    hit(t0,amp,pan,True,.72)
    for j in range(3):
        t=grid(.36);v=U(.72,1.32)
        y=ring(t,[(622,.22,.08),(1097,.19,.046),(1539,.15,.04),(3491,.091,.03),(4627,.052,.022),(8674,.041,.016)],1.,v)
        y+=air(t,905,11200)*shape(t,.0003,.016)*.119
        place('hunt',t0+j*.014+U(0,.006),y,amp*.674,pan,.7)
    t=grid(.124)
    q=air(t,1160,2709)*modul(t,54,.287)*shape(t,.008,.032)
    q+=glide(t,U(1780,2110),570,.051)*shape(t,.02,.025)
    place('hunt',t0+.03,q,amp*.47,pan,.75)
for i,f in enumerate([-2.,3.9,7.1,13.2,18.83,25.2,28.63,34.,39.,42.61,49.28,54.4,57.18,63.1,68.52,71.1]):
    clatter(frame(f),(.089+.179*i/16)*U(.79,1.12),-.635+U(-.196,.25))
for f,l,p in [(92,.16,-.84),(94,.15,-.57),(99,.281,-.4),(101,.345,-.24),(106,.32,.03),(107.9,.279,.21),(112.5,.234,.37),(114.4,.275,.55),(119.6,.206,.64),(121.4,.16,.791),(127,.113,.713),(129,.081,.56)]:
    clatter(frame(f),l,p)
# close mask: inhale/exhale shaped from turbulent bands and weak vocal fold resonances
def breath(t0,d,amp,inhale,pan=0):
    t=grid(d);x=t/d
    if inhale:
        env=gate(x,[(0,0),(.17,.53),(.34,.63),(.66,1),(.86,.7),(1,0)])
        airy=(.49*air(t,791,1424)+.37*air(t,1361,1946)+.24*air(t,2434,5240)+.82*air(t,454,692))
        airy+=.14*loose(t,132,.15)+.25*air(t,206,429)
    else:
        env=gate(x,[(0,0),(.11,.99),(.29,.81),(.55,.56),(.77,.39),(.93,.07),(1,0)])
        airy=.84*air(t,274,513)+.43*air(t,631,990)+.19*air(t,1920,4150)+.43*air(t,97,198)
        airy+=.15*loose(t,142,.07)+.067*glide(t,173,112,.13)
    sig=airy*env*modul(t,6.25,.092)
    sig=sg.sosfilt(sg.butter(2,4936,fs=S,output='sos'),sig)
    place('helmet',t0,sig,amp,pan,.074)
    place('helmet',t0+.0113,sig,.167*amp,-.24,.048)
for i,(t0,d) in enumerate([(-.02,.234),(.232,.283),(.59,.281),(.908,.237),(1.178,.345),(1.587,.303),(1.95,.28),(2.25,.4),(2.756,.346),(3.434,.36),(4.071,.272),(4.69,.58),(5.414,.48),(6.29,.315),(7.166,.41)]):
    breath(t0,d,.049 if i<8 else (.032 if i<14 else .018),not i%2,U(-.09,.09))
def toggle(f,g,pan):
    t=grid(.167)
    x=ring(t,[(1465,.37,.027),(3254,.33,.021),(698,.32,.014),(5290,.19,.01)])
    x+=glide(t,578,186,.005)*shape(t,.00016,.012)+.36*air(t,471,4031)*shape(t,.0005,.016)
    place('lure',frame(f),x,g,pan,.438)
toggle(76.7,.198,-.14);toggle(78.5,.224,-.14);toggle(84,.118,-.26)
def chirp(f,amp,pan,lohi):
    t=grid(.155 if lohi else .137)
    env=gate(t,[(0,0),(.002,.64),(.005,1),(.047,.97),(.074,.82),(.11,0)])
    fr=(1461 if lohi else 1051)*(1+.019*np.exp(-t/.004))
    sig=(note(t,fr)+.24*note(t,fr*2)+.068*note(t,fr*3)+.157*note(t,fr*.5))*env
    place('lure',frame(f),sig,amp,pan,.48)
for j,(f,g,p) in enumerate([(79,.089,-.09),(86,.09,-.27),(101,.054,.514),(108,.049,.69),(124,.029,.753),(131,.021,.819),(146,.044,.681),(154,.072,-.043),(168,.091,.06),(175,.091,.185),(190,.078,.116),(197,.065,.12)]):
    chirp(f,g,p,not j%2)
def whistle(t0,d,rise,pan,level):
    t=grid(d)
    x=air(t,311,1750)*.31+air(t,74,292)*.93+air(t,3215,7190)*.067
    x+=glide(t,276 if rise else 845,862 if rise else 208,d*.5)*.209
    env=np.sin(t/d*np.pi)**1.5
    place('lure',t0,x*env,level,pan,.56)
whistle(frame(86),.37,False,.23,.087)
whistle(frame(146),.445,True,.24,.141)
def collide(f,amp,v,pan):
    t=grid(1.18)
    x=ring(t,[(189,.28,.12),(369,.19,.082),(834,.18,.061),(1361,.126,.087),(1954,.122,.091),(3057,.115,.069),(5828,.114,.054)],.789/v,v)
    for j in range(13):
        x+=ring(t,[(rng.uniform(1213,6871),.056,.068)],.77,v)
    x+=air(t,173,4643)*shape(t,.00041,.029)*.453
    x+=air(t,438,9871)*shape(t,.00025,.022)*.35
    x+=air(t,89,410)*shape(t,.00045,.057)*.37
    x+=glide(t,229*v,66*v,.021)*shape(t,.00039,.108)*.65
    place('lure',frame(f),x,amp,pan,.52)
for cue in [(103,.094,1.54,.644),(110,.064,1.4,.72),(115,.044,1.35,.71),(141,.098,1.51,.683),(155,.519,1,-.32),(165,.256,1.42,-.11),(171,.123,1.58,.017),(174,.069,1.4,.07),(176,.076,1.56,.1),(179,.039,1.41,.131),(181,.025,1.54,.12)]:
    collide(*cue)
# articulated air rush under the gallop
whistle(3.786,.69,False,-.56,.091);whistle(4.013,.771,True,.494,.068)

# wet predator throat. Moving glottal pulse train drives six formants, then breaks into an exhale.
def snarl(t0,d,gain,pan,close=False):
    t=grid(d)
    u=t/d
    pitch=np.interp(u,[0,.09,.4,.58,.92,1],[57,43,33,40,26,16] if close else [93,74,122,97,62,41])
    pitch=pitch*(1+.047*freq(t,9.2)+.063*freq(t,6)+.038*air(t,11,112))
    cycle=np.cumsum(pitch)/S
    glottal=np.exp(-7.8*(cycle%1))+.26*np.exp(-16*((cycle*.49)%1))
    rumble=norm(band(glottal,37,160))
    g=glottal*(1+.29*air(t,240,1320))
    tonal=np.zeros(len(t))
    for center,weight in [(132,.48),(223,.61),(369,.523),(622,.261),(911,.19),(1654,.146),(3187,.065)]:
        tonal+=weight*norm(band(g,center*.814,center*1.159))
    airpipe=.79*air(t,204,387)+.57*air(t,468,858)+.33*air(t,712,1630)+.218*air(t,2910,7856)
    growl=np.tanh(.88*tonal+.63*rumble)*.94+airpipe*(.34+1.35*g)
    env=gate(u,[(0,0),(.071,.773),(.14,.884),(.354,1.),(.54,.69),(.68,.79),(.875,.485),(1,0)])
    place('last' if close else 'hunt',t0,growl*env,gain,pan,.173 if close else .8)
snarl(.688,.726,.041,-.29);snarl(2.155,.978,.049,-.72)
snarl(4.003,.723,.112,.169)
snarl(8.736,1.238,.149,.023,True)
breath(8.78,1.22,.073,False,.16)
# theatre transients: sudden air displacement and deck resonance, no scoring
t=grid(1.29)
s=glide(t,116,35,.106)*shape(t,.009,.342)+.17*glide(t,497,130,.092)*shape(t,.006,.073)
s+=air(t,42,257)*shape(t,.011,.16)*.45
place('last',frame(213),s,.369,0,.4)
for i in range(23):
    t=grid(.076);f=U(361,1045)
    x=glide(t,f,2*f,.009)*shape(t,.00065,.008)+air(t,790,4194)*shape(t,.0008,.012)*.39
    place('last',U(8.751,9.8),x,U(.018,.061),U(-.38,.38),.24)
# early steel reflections and scattered late decay
for side in [0,1]:
    t=grid(1.57);h=np.zeros_like(t)
    for delay,mag in [(.017,.523),(.025,.398),(.053,-.31),(.062,.26),(.091,.223),(.115,-.135),(.166,.094),(.217,.073)]:
        h[int(S*(delay+U(-.004,.004)))]=mag
    h+=air(t,107,7610)*np.exp(-t/.205)*.014*gate(t,[(0,0),(.031,0),(.092,1.)])
    h=band(h,79,6810)
    tracks['room'][:,side]=sg.fftconvolve(send[:,side]*.71+send[:,1-side]*.39,h,'full')[:N]
t=grid(T)
levels={'air':.836,'boots':1.,'helmet':1.06,'lure':1.,'hunt':1.07,'last':1.,'room':.788}
master=sum([tracks[k]*levels[k] for k in tracks])
master=band(master,27.,17300.)
master*=gate(t,[(0,.016),(.027,1),(7.6,.98),(8.27,.902),(8.687,.643),(8.744,1),(9.732,1),(9.754,.001),(10.,0)])[:,None]
out=Path('edit');out.mkdir(exist_ok=True)
for k,tr in tracks.items():
    sf.write(out/(k+'.wav'),tr,S,subtype='FLOAT')
mix=np.tanh(master*1.36)*.872
sf.write(out/'FETCH_mix.wav',mix,S,subtype='PCM_24')
print('STEREO MIX',20*np.log10(np.max(abs(mix))),20*np.log10(rms(mix)),np.corrcoef(mix.T)[0,1])

