# every sound sits on the moment its piece arrives; never the same sound twice in a row
import re,subprocess,glob,sys
src=open('src/Reel.jsx').read()[lambda s:s.index('export const SC')] if 0 else open('src/Reel.jsx').read().split('export const SC=[')[1]
ev=[]; cur=0; pre=.4; din='bloom'
K={'pop':'pop','circle':'pop','drop':'tap','slam':'tap','flip':'flick','fold':'flick','twirl':'flick','unroll':'slide'}
for l in src.split('\n'):
    m=re.match(r"\{s:([\d.]+),(?:me:\{.*\},)?m:\{(.*?)\}",l)
    if m:
        cur=float(m[1]); ev.append((cur,'cut')); q=re.search(r'pre:([\d.]+)',m[2]); pre=float(q[1]) if q else .4; q=re.search(r"in:'(\w+)'",m[2]); din=q[1] if q else 'bloom'; continue
    m=re.search(r'\bt=\{([\d.]+)\}',l)
    if not m: continue
    t=float(m[1])
    if '<Hand' in l or '<Draw' in l: ev.append((t,'pen')); continue
    if 'from="pop"' not in l and ' wait' not in l and t<cur+pre: continue   # already on screen, no sound
    q=re.search(r" in='(\w+)'",l); kind=q[1] if q else 'pop' if 'from="pop"' in l else din
    if '<Stamp' in l: ev.append((t+.15,'stamp')); continue
    ev.append((t+{'drop':.22,'slam':.18,'pop':0}.get(kind,.05),K.get(kind,'slide')))
for t in (33.6,33.9,34.12,34.58,34.74): ev.append((t+.05,'slide'))   # hangers on the rail
for t in (5.42,5.67,5.96,6.22,6.7): ev.append((t+.3,'flick'))
for i in range(6): ev.append((54.56+i*.13,'flick'))
for i in range(4): ev.append((58.4+i*.3,'pen'))
for t in (60.76,61.1,61.37,61.64,62.46,62.97): ev.append((t+.5,'coin'))
for t in (42.47,42.75,43.09,43.37,43.86,44.16): ev.append((t,'click'))
# her cut-out: a paper sound when she arrives and a soft flick when she changes pose
for m in re.finditer(r"\{s:([\d.]+),me:\{p:(\[.*?\]\])(.*?)\},m:",src):
    for t in re.findall(r"',([\d.]+)",m[2]): ev.append((float(t),'flick'))
    for t in re.findall(r"path:\[\{t:([\d.]+)",m[3]): ev.append((float(t)+.05,'slide'))
    for t in re.findall(r"hat:\{.*?t:([\d.]+)",m[3]): ev.append((float(t)+.2,'tap'))
    if 'from:' in m[3]: ev.append((float(m[1])+.16,'slide' if re.search("rise|left|right|swing",m[3]) else 'flick'))
for t in (95.53,97.5): ev.append((t,'flick'))
ev.sort(); pr={'stamp':0,'coin':0,'cut':1,'pop':2,'pen':2,'click':2,'flick':3,'tap':3,'slide':4}
keep=[]
for e in ev:
    if keep and e[0]-keep[-1][0]<.13:
        if pr[e[1]]<pr[keep[-1][1]]: keep[-1]=e
        continue
    keep.append(e)
B='sfx/'
V={'cut':[('cut1',.5),('cut2',.5),('cut3',.5)],'pop':[('pop1',.38),('pop2',.38),('pop3',.34)],'pen':[('pen1',.4),('pen2',.4)],'tap':[('tap1',.5),('tap2',.5),('tap3',.45)],'slide':[('sl1',.34),('sl2',.34),('sl3',.34)],'flick':[('fl1',.4),('fl2',.4),('fl3',.4)],'stamp':[('stamp',.6)],'coin':[('coin1',.35),('coin2',.35)],'click':[('ck1',.5),('ck2',.5)]}
n={k:0 for k in V}; used={}; fc=[]; 
for t,k in keep:
    f,g=V[k][n[k]%len(V[k])]; n[k]+=1; used.setdefault(f,[]).append((t,g))
inp=['-i','audio/voice.wav']; labs=['[0:a]aresample=48000,apad=pad_dur=1[v]']; outs='[v]'; j=0
for i,(f,l) in enumerate(used.items(),1):
    inp+=['-i',B+f+'.wav']; labs.append(f'[{i}:a]aresample=48000,aformat=channel_layouts=mono,asplit={len(l)}'+''.join(f'[s{j+x}]' for x in range(len(l))))
    for t,g in l: labs.append(f'[s{j}]volume={g},adelay={int(t*1000)}:all=1[d{j}]'); outs+=f'[d{j}]'; j+=1
labs.append(f'{outs}amix=inputs={j+1}:normalize=0:duration=first,alimiter=limit=0.85[o]')
open('/tmp/fc.txt','w').write(';\n'.join(labs))
subprocess.run(['ffmpeg','-v','error','-y',*inp,'-filter_complex_script','/tmp/fc.txt','-map','[o]','-t','100.34','-c:a','aac','-b:a','192k','public/mix.m4a'],check=True)
print(len(keep),'sounds',n)
