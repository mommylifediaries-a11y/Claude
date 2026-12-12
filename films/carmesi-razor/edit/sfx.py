# Small synthesised sound effects (no samples, no outside services).
import numpy as np
SR=48000
_r=np.random.default_rng(11)
def env(n,a=0.003,d=0.1):
    t=np.arange(n)/SR; return np.minimum(1,t/max(a,1e-4))*np.exp(-t/d)
def lowpass(x,c):
    y=np.empty_like(x); a=0.0
    cs=np.broadcast_to(c,x.shape)
    for i in range(len(x)): a+=cs[i]*(x[i]-a); y[i]=a
    return y
def pop(g=1):
    n=int(.12*SR); t=np.arange(n)/SR; f=900*np.exp(-t*30)+260
    return g*np.sin(2*np.pi*np.cumsum(f)/SR)*env(n,.001,.035)
def twinkle(base=1760,notes=5,g=1):
    out=np.zeros(int((.5+notes*.06)*SR))
    for k in range(notes):
        f=base*2**([0,4,7,12,16,19][k%6]/12); n=int(.5*SR); t=np.arange(n)/SR
        s=(np.sin(2*np.pi*f*t)+.3*np.sin(2*np.pi*f*2.01*t))*env(n,.002,.12); i=int(k*.06*SR); out[i:i+n]+=s
    return g*out/notes*1.6
def whoosh(d=.45,lo=.02,hi=.25,g=1):
    n=int(d*SR); x=_r.normal(0,1,n); t=np.linspace(0,1,n)
    return g*lowpass(x,lo+hi*t)*np.sin(np.pi*t)**2*3
def swipe(g=1):
    n=int(.3*SR); x=_r.normal(0,1,n); t=np.linspace(0,1,n)
    return g*lowpass(x,.05+.35*np.sin(np.pi*t))*np.sin(np.pi*t)**1.5*2.2
def shutter(g=1):
    n=int(.09*SR); x=_r.normal(0,1,n); e=np.zeros(n); e[:int(.012*SR)]=1; e[int(.05*SR):int(.062*SR)]=.8
    return g*x*e*.5
def chime(f=1318.5,g=1):
    n=int(1.2*SR); t=np.arange(n)/SR
    return g*(np.sin(2*np.pi*f*t)+.5*np.sin(2*np.pi*f*2.76*t)+.25*np.sin(2*np.pi*f*5.4*t))*env(n,.002,.35)*.6
def peel(d=.55,g=1):
    n=int(d*SR); out=np.zeros(n); t=np.linspace(0,1,n)
    for _ in range(int(140*d)):
        i=_r.integers(0,n-800); L=_r.integers(80,600); out[i:i+L]+=_r.normal(0,1,L)*np.hanning(L)*_r.uniform(.2,1)
    hp=out-lowpass(out,np.full(n,.08))
    return g*hp*(.4+.6*t)*1.2
