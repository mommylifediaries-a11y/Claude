import subprocess,sys,json
S='/tmp/claude-0/s/682109485492/scratchpad'; SND='/home/user/Claude/my-styles/reel-moves/sfx/sounds'
opt=int(sys.argv[1]); vin=sys.argv[2]; out=sys.argv[3]
st,dur,lf={1:(0.11,0.85,0.9),2:(0.13,0.8,0.36),3:(0.14,0.55,0.9),4:(0.1,0.95,0.9)}[opt]
last=json.load(open(f'{S}/c/r{opt}/sched.json'))['last']
ev=[('whoosh-deep',0.25,-14)]
for i in range(5):
    ev.append(('whoosh-fast',0.3+i*st,-20))
    ev.append(('impact' if opt==2 else 'click',0.3+i*st+dur*lf-(0.02),-22 if opt==2 else -16))
on=last+0.12; ev+= [('flash-hit',on,-12),('sparkle',on+0.05,-18)]
args=['ffmpeg','-v','error','-y','-i',vin]; fc=[]
for k,(n,t,db) in enumerate(ev):
    args+=['-i',f'{SND}/{n}.wav']
    fc.append(f'[{k+1}:a]volume={db}dB,adelay={int(t*1000)}:all=1[s{k}]')
fc.append('[0:a]'+''.join(f'[s{k}]' for k in range(len(ev)))+f'amix=inputs={len(ev)+1}:normalize=0:duration=first[a]')
args+=['-filter_complex',';'.join(fc),'-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k',out]
subprocess.run(args,check=True)
