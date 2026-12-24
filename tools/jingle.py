import numpy as np, subprocess
SR=44100; BPM=72; Q=60/BPM
def hz(n):  # midi
    return 440*2**((n-69)/12)
NM={'C':0,'C#':1,'D':2,'D#':3,'E':4,'F':5,'F#':6,'G':7,'G#':8,'A':9,'A#':10,'B':11}
def m(s):
    o=int(s[-1]);return 12*(o+1)+NM[s[:-1]]
bars=8; LOOP=bars*4*Q; L=int((LOOP+4)*SR)
out=np.zeros((L,2))
rng=np.random.default_rng(7)
def add(sig,t,pan=0.0):
    i=int(t*SR);n=min(len(sig),L-i)
    out[i:i+n,0]+=sig[:n]*(1-pan)*.5
    out[i:i+n,1]+=sig[:n]*(1+pan)*.5
def piano(n,dur,vel=.5):
    f=hz(n);d=dur+1.6;t=np.arange(int(d*SR))/SR
    B=.0004;s=np.zeros_like(t)
    for k,a in enumerate([1,.55,.3,.18,.1,.06,.035],1):
        fk=f*k*np.sqrt(1+B*k*k)
        if fk>16000:break
        s+=a*np.sin(2*np.pi*fk*t+rng.random()*6)*np.exp(-t*(1.1+k*.55)*(f/260)**.35)
    att=np.minimum(1,t/.004)
    rel=np.where(t>dur,np.exp(-(t-dur)*5),1)
    return s*att*rel*vel
def bell(n,vel=.25):  # music box sparkle
    f=hz(n);t=np.arange(int(2.4*SR))/SR
    s=(np.sin(2*np.pi*f*t)+.4*np.sin(2*np.pi*f*2.76*t)*np.exp(-t*6)+.2*np.sin(2*np.pi*f*5.4*t)*np.exp(-t*12))
    return s*np.exp(-t*1.9)*np.minimum(1,t/.002)*vel
def pad(ns,t0,dur,vel=.05):
    t=np.arange(int((dur+1.5)*SR))/SR;s=np.zeros_like(t)
    for n in ns:
        for det in (-.12,.12):
            s+=np.sin(2*np.pi*hz(n)*(1+det/100)*t)
    env=np.minimum(1,t/.9)*np.where(t>dur,np.exp(-(t-dur)*2.5),1)
    add(s*env*vel,t0)
# Chorus chords: A | E/G# | Dadd9 | A, twice
V={'A':['A2','E3','A3','C#4'],'E/G#':['G#2','E3','G#3','B3'],'Dadd9':['D3','A3','E4','F#4']}
prog=['A','E/G#','Dadd9','A','A','E/G#','Dadd9','A']
for b,c in enumerate(prog):
    t0=b*4*Q; ns=[m(x) for x in V[c]]
    for k,p in enumerate([0,2,1,3,2,1,3,2]):
        add(piano(ns[p],Q*.9,.24 if k else .32),t0+k*Q/2+rng.normal(0,.004),pan=-.25+p*.12)
    pad([n+12 for n in ns[1:]],t0,4*Q)
mel=[('E4',1),('A4',.5),('B4',.5),('C#5',2),
 ('B4',.5),('A4',.5),('G#4',1),('B4',2),
 ('F#4',1),('A4',.5),('D5',.5),('C#5',1),('B4',1),
 ('A4',1),('C#5',1),('E4',2),
 ('E4',1),('A4',.5),('B4',.5),('C#5',1),('E5',1),
 ('E5',1),('D5',.5),('B4',.5),('G#4',2),
 ('F#4',.5),('A4',.5),('D5',1),('C#5',.5),('B4',.5),('A4',1),
 ('B4',2),('A4',2)]
t=0
for n,b in mel:
    mn=m(n); tt=t*Q+rng.normal(0,.006)
    add(piano(mn,b*Q*.95,.42),tt,pan=.1)
    add(bell(mn+12,.16 if b<2 else .2),tt,pan=.2)
    t+=b
# simple stereo room: a few delayed taps
rev=np.zeros_like(out)
for d,g in [(.031,.25),(.047,.2),(.071,.16),(.113,.12),(.167,.09),(.239,.06)]:
    i=int(d*SR);rev[i:,0]+=out[:-i,1]*g;rev[i:,1]+=out[:-i,0]*g
out=out+rev*.6
n=int(LOOP*SR);tail=out[n:];out=out[:n].copy();out[:len(tail)]+=tail
out/=np.abs(out).max()*1.12
pcm=(out*32767).astype('<i2').tobytes()
subprocess.run(['ffmpeg','-v','error','-y','-f','s16le','-ar',str(SR),'-ac','2','-i','-','-af','highpass=f=40,acompressor=threshold=-18dB:ratio=2:attack=10:release=200,volume=1.6,alimiter=limit=0.9','-ar','44100','-c:a','libmp3lame','-b:a','128k','jingle.mp3'],input=pcm,check=True)
