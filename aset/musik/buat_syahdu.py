import numpy as np, wave
sr=48000; T=34; n=sr*T; rng=np.random.default_rng(7)
f=lambda m:440*2**((m-69)/12)
dry=np.zeros((n,2)); pad=np.zeros((n,2))
def piano(t,m,v,pan):
    L=int(sr*6); x=np.arange(L)/sr; s=np.zeros(L)
    for k,a in enumerate([1,.32,.12,.05,.02],1):
        s+=a*np.sin(2*np.pi*f(m)*k*(1+.0002*k*k)*x)*np.exp(-x*(.55+.45*k))
    s*=np.minimum(x/.018,1)*np.minimum((6-x)/.5,1)
    i=int(t*sr); e=min(n,i+L); s=s[:e-i]*v
    dry[i:e,0]+=s*(1-pan); dry[i:e,1]+=s*pan
def padn(t,d,m,v):
    L=int(sr*(d+3)); x=np.arange(L)/sr
    env=np.clip(x/2.5,0,1)*np.clip((d+3-x)/3,0,1); env=env*env*(3-2*env)
    i=int(t*sr); e=min(n,i+L)
    for c,det in ((0,.9985),(1,1.0015)):
        s=sum(a*np.sin(2*np.pi*f(m)*k*det*x+k+c) for k,a in ((1,1),(2,.18),(3,.05)))*env*v
        pad[i:e,c]+=s[:e-i]
# Dmaj9 - Bm7 - Gmaj9 - Asus, 8 detik per akor
ak=[([38,50,57,61,64],[66,69,73,76]),([35,47,54,57,62],[66,69,74,73]),([31,43,50,57,59],[66,71,74,69]),([38,50,57,61,64],[66,73,69,66])]
for j,(p,mel) in enumerate(ak):
    t=j*8
    for m in p: padn(t,8,m,.05 if m>45 else .07)
    piano(t+.4,p[1],.16,.45); piano(t+.9,p[2],.12,.5)
    for q,m in enumerate(mel): piano(t+1.8+q*1.6+rng.uniform(-.05,.05),m,.17-.02*q,.4+.06*q)
ir_n=int(sr*3.5); ti=np.arange(ir_n)/sr
def rev(x):
    N=1<<int(np.ceil(np.log2(n+ir_n))); o=np.zeros_like(x)
    for c in (0,1):
        h=rng.normal(size=ir_n)*np.exp(-ti*1.7); H=np.fft.rfft(h,N); fr=np.fft.rfftfreq(N,1/sr)
        H*=1/(1+(fr/1800)**2); h2=np.fft.irfft(H,N)[:ir_n]; h2/=np.sqrt((h2**2).sum())
        o[:,c]=np.fft.irfft(np.fft.rfft(x[:,c],N)*np.fft.rfft(h2,N),N)[:n]
    return o
y=dry+pad+.55*rev(dry+.3*pad)
t=np.arange(n)/sr; y*=np.clip(t/1.0,0,1)[:,None]; y*=.6/np.abs(y).max()
w=wave.open("tenang-3.wav","wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes((y*32767).astype("<i2").tobytes()); w.close()
