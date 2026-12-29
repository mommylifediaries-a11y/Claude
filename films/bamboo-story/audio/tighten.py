# Shorten the pauses in the voice and speed it slightly. Writes voice.wav and words.json (times in the finished voice).
import subprocess, json, numpy as np, wave
SR=48000; KEEP=.17; TARGET=32.3
W="""बहुत .239 समय .563 पहले, .883 एक 1.683 किसान 1.883 ने 2.323 बांस 2.723 का 3.083 एक 3.363 नन्हा 3.603 सा 4.163 बीज 4.363 बोया। 4.683 वो 5.683 हर 5.923 रोज़ 6.243 उसे 6.563 पानी 6.843 देता। 7.163 एक 8.243 हफ़्ता 8.483 बीत 8.883 गया। 9.163 कुछ 10.003 नहीं। 10.243 एक 11.123 महीना 11.363 बीत 11.883 गया। 12.163 कुछ 12.883 नहीं। 13.123 लोग 14.083 उस 14.403 पर 14.563 हँसने 14.763 लगे। 15.203 बोले, 15.923 अरे, 16.603 अपना 16.963 समय 17.363 क्यों 17.683 बर्बाद 17.843 कर 18.243 रहे 18.403 हो? 18.643 कुछ 19.123 भी 19.363 तो 19.523 नहीं 19.683 उग 19.923 रहा! 20.083 लेकिन 20.963 किसान 21.283 उसे 21.923 पानी 22.203 देता 22.603 रहा। 22.963 और 23.763 फिर 24.003 एक 24.403 दिन... 24.603 एक 25.363 नन्हा 25.683 सा 26.243 अंकुर 26.483 निकल 26.843 आया! 27.163 वो 27.99 बढ़ता 28.203 गया, 28.643 और 29.443 ऊँचा, 29.603 और 30.403 ऊँचा! 30.563 जानते 31.523 हो 31.923 क्यों? 32.083 क्योंकि 32.861 जब 33.203 किसी 33.403 को 33.683 कुछ 33.963 भी 34.243 उगता 34.483 हुआ 34.803 नहीं 35.043 दिख 35.323 रहा 35.523 था, 35.763 तब 36.483 भी 36.763 वो 36.963 ज़मीन 37.123 के 37.563 नीचे, 37.723 अपनी 38.403 जड़ें 38.883 मज़बूत 39.203 कर 39.643 रहा 39.803 था। 40.083 END 40.5""".split()
words=[(W[i],float(W[i+1])) for i in range(0,len(W),2)]
raw=subprocess.run(['ffmpeg','-v','error','-i','voice-raw.mp3','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout
x=np.frombuffer(raw,np.float32)
h=SR//100; n=len(x)//h; rms=np.sqrt((x[:n*h].reshape(n,h)**2).mean(1)); quiet=rms<max(.006,rms.max()*.018)
cuts=[];i=0
while i<n:
    if quiet[i]:
        j=i
        while j<n and quiet[j]: j+=1
        L=(j-i)/100; keep=KEEP if i>0 and j<n else .04
        if L>keep+.04:
            a=i/100+keep*.6 if i>0 else 0; b=j/100-keep*.4 if j<n else j/100
            cuts.append((a,b))
        i=j
    else: i+=1
out=[];p=0;f=int(.006*SR)
for a,b in cuts+[(len(x)/SR,len(x)/SR)]:
    s=x[int(p*SR):int(a*SR)].copy()
    if len(s)>2*f: s[:f]*=np.linspace(0,1,f); s[-f:]*=np.linspace(1,0,f)
    out.append(s); p=b
y=np.concatenate(out); d=len(y)/SR; tempo=max(1,d/TARGET)
print('raw',len(x)/SR,'trimmed',d,'tempo',tempo,'cuts',[(round(a,2),round(b-a,2)) for a,b in cuts])
m=lambda t:(t-sum(max(0,min(t,b)-a) for a,b in cuts))/tempo
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-af',f'atempo={tempo},loudnorm=I=-16:TP=-2','-ar',str(SR),'voice.wav'],input=y.astype(np.float32).tobytes())
json.dump([[w,round(m(t),2)] for w,t in words],open('words.json','w'),ensure_ascii=False)
print(json.dumps([[w,round(m(t),2)] for w,t in words],ensure_ascii=False))
