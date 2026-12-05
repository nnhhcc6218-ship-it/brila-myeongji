import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, lfilter
SR=44100; T=34.0; N=int(SR*T)
out=np.zeros((N,2))
rng=np.random.default_rng(7)
def add(sig,t,gain=1.0,pan=0.0):
    i=int(t*SR); j=min(N,i+len(sig))
    if i>=N: return
    s=sig[:j-i]*gain
    out[i:j,0]+=s*(1-pan)/1; out[i:j,1]+=s*(1+pan)/1
def env(n,a,d):
    t=np.arange(n)/SR; e=np.exp(-t/d); k=int(a*SR)
    if k>0: e[:k]*=np.linspace(0,1,k)
    return e
def kick():
    n=int(.45*SR); t=np.arange(n)/SR
    f=45+110*np.exp(-t*30); ph=2*np.pi*np.cumsum(f)/SR
    return np.sin(ph)*np.exp(-t*7)
def hat():
    n=int(.06*SR); x=rng.standard_normal(n)
    b,a=butter(4,7000/(SR/2),'high'); return lfilter(b,a,x)*env(n,0,.015)
def clap():
    n=int(.25*SR); x=rng.standard_normal(n)
    b,a=butter(2,[900/(SR/2),3500/(SR/2)],'band'); return lfilter(b,a,x)*env(n,.002,.07)
def note(f,dur,kind='pad'):
    n=int(dur*SR); t=np.arange(n)/SR
    if kind=='pad':
        s=sum(np.sin(2*np.pi*f*d*t) for d in (1,1.004,0.996,2.002))*0.25
        e=np.minimum(1,t/.4)*np.minimum(1,(dur-t)/.4).clip(0)
        return s*e
    if kind=='bass':
        s=np.sign(np.sin(2*np.pi*f*t))*.4+np.sin(2*np.pi*f*t)
        b,a=butter(2,400/(SR/2)); s=lfilter(b,a,s)
        return s*np.minimum(1,t/.01)*np.exp(-t*2.5)
    if kind=='bell':
        s=np.sin(2*np.pi*f*t)+.3*np.sin(2*np.pi*f*2*t)+.1*np.sin(2*np.pi*f*3.01*t)
        return s*np.minimum(1,t/.005)*np.exp(-t*2.2)
def riser(dur):
    n=int(dur*SR); t=np.arange(n)/SR; x=rng.standard_normal(n)
    out=np.zeros(n); seg=2048
    for k in range(0,n,seg):
        fc=500+8000*(k/n)**2; b,a=butter(2,fc/(SR/2)); out[k:k+seg]=lfilter(b,a,x[k:k+seg])
    return out*(t/dur)**2
def impact():
    n=int(2.5*SR); t=np.arange(n)/SR
    boom=np.sin(2*np.pi*(40+60*np.exp(-t*8))*t)*np.exp(-t*1.6)
    x=rng.standard_normal(n); b,a=butter(2,2500/(SR/2)); nz=lfilter(b,a,x)*np.exp(-t*5)*.5
    return boom+nz
A,F,C,G=[220,261.63,329.63],[174.61,220,261.63],[196,261.63,329.63],[196,246.94,293.66]
chords=[A,F,C,G]; roots=[55,43.65,65.41,49]
# pad all through
for bar in range(17):
    t0=bar*2; ch=chords[bar%4]
    g=0.10 if (t0<3 or 25<=t0<29.5) else 0.07
    for f in ch: add(note(f,2.05),t0,g)
# drums
def beats(a,b,k=True,h=True,c=True,bass=True,kg=.9):
    t=a
    while t<b-1e-6:
        bi=int(round(t/0.5))
        if k: add(kick(),t,kg)
        if h: add(hat(),t+0.25,.25,0.3); add(hat(),t,.12,-0.3)
        if c and bi%2==1: add(clap(),t,.35)
        if bass:
            add(note(roots[int(t//2)%4],.45,'bass'),t,.35)
        t+=0.5
for t in np.arange(1.0,3.0,1.0): add(kick(),t,.6)
beats(3,13,c=True,bass=True)
add(riser(2.5),13.0,.35)
for t in (13,14): add(kick(),t,.5)
add(impact(),15.5,.9)
beats(15.5,25)
# emotional bells
mel=[(25.0,659.25),(25.5,523.25),(26.0,440),(27.0,523.25),(27.5,587.33),(28.0,659.25),(28.5,783.99)]
for t,f in mel: add(note(f,1.5,'bell'),t,.18,0.2)
add(riser(1.0),28.5,.25)
add(impact(),29.5,.8)
beats(29.5,33.5,h=True,c=False,bass=True,kg=.7)
for t,f in [(31.5,659.25),(32.5,880)]: add(note(f,1.8,'bell'),t,.15)
# fade
fl=int(1.2*SR); out[-fl:]*=np.linspace(1,0,fl)[:,None]
out/=np.abs(out).max()*1.05
wavfile.write('/home/claude/reel11/assets/bgm_raw.wav',SR,(out*32767).astype(np.int16))
