"""Instagram reels through Apify's free plan ($5 a month, this script stops there; the key is added by the cloud environment, never in code).
  reels.py views ID...  -> views, likes, comments into stats/latest.json (about $0.003 a reel, at most 25 a run)
  reels.py words ID...  -> spoken words into words/ID.json, written out on this machine (at most 10 a run)
Only for reels she said Yes to. Never use Apify's own transcript add-on (dear), vidIQ credits or a login."""
import sys,os,json,re,time,subprocess,tempfile
VENV=os.path.expanduser('~/tools/whisper/.venv/bin/python')
mode,ids=sys.argv[1],list(dict.fromkeys(sys.argv[2:]))
if mode not in('views','words') or not ids:sys.exit(__doc__)
if mode=='words' and os.path.realpath(sys.prefix)!=os.path.realpath(os.path.dirname(os.path.dirname(VENV))):os.execv(VENV,[VENV]+sys.argv)
os.chdir(os.path.dirname(os.path.abspath(__file__)));ids=ids[:25 if mode=='views' else 10]
now=lambda:time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())
def api(path,body=None):
    c=['curl','-s','-m','90','https://api.apify.com/v2/'+path]+(['-X','POST','-H','Content-Type: application/json','-d',json.dumps(body)] if body else [])
    d=json.loads(subprocess.run(c,capture_output=True,text=True).stdout)
    if isinstance(d,dict) and d.get('error'):sys.exit('APIFY: '+d['error'].get('message','refused'))
    return d
L=api('users/me/limits')['data'];free=api('users/me')['data'].get('plan',{}).get('monthlyUsageCreditsUsd',0)  # the account's own limit can be higher than what is free
left=min(free,L['limits']['maxMonthlyUsageUsd'],5)-L['current']['monthlyUsageUsd']
if left<.1:sys.exit('APIFY: free amount used up until '+L['monthlyUsageCycle']['endAt'][:10])
r=api(f'acts/apify~instagram-reel-scraper/runs?maxTotalChargeUsd={.01+.003*len(ids):.3f}&waitForFinish=60',{'username':[f'https://www.instagram.com/reel/{i}/' for i in ids],'resultsLimit':1})['data']
for _ in range(8):
    if r['status'] not in('READY','RUNNING'):break
    r=api(f"actor-runs/{r['id']}?waitForFinish=60")['data']
got={x['shortCode']:x for x in api(f"datasets/{r['defaultDatasetId']}/items") if x.get('shortCode')}
print(r['status'],len(got),'of',len(ids),'reels; free amount left about $%.2f'%left)
S=json.load(open('stats/latest.json'))
for i,x in got.items():
    o=S['items'].get(i,{});n={k:x[f] for k,f in dict(views='videoPlayCount',likes='likesCount',comments='commentsCount').items() if isinstance(x.get(f),int) and x[f]>=0}
    if o.get('views') and n.get('views',0)>=o['views']:n['prevViews']=o['views']
    S['items'][i]={**o,**n}
if got:S['at']=now();json.dump(S,open('stats/latest.json','w'),separators=(',',':'))
if mode=='views':sys.exit()
import wave,numpy as np
from faster_whisper import WhisperModel
m=WhisperModel('large-v3-turbo',device='cpu',compute_type='int8',cpu_threads=4);os.makedirs('words',exist_ok=True)
for i in ids:
    x=got.get(i,{});u=x.get('audioUrl') or x.get('videoUrl')
    if not u:print(i,'NO SOUND');continue
    with tempfile.TemporaryDirectory() as t:
        subprocess.run(['curl','-sL','-m','120','-o',t+'/a',u])
        if subprocess.run(['ffmpeg','-v','error','-i',t+'/a','-vn','-ac','1','-ar','16000',t+'/a.wav']).returncode:print(i,'NO SOUND');continue
        w=wave.open(t+'/a.wav');a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
    p=dict(m.detect_language(a,vad_filter=True,language_detection_segments=3)[2])
    # Mixed Hindi and English is heard as English and badly translated: write it as Hindi when there is any Hindi in it
    lang='hi' if sum(p.get(k,0) for k in('hi','ur','pa','mr'))>=.03 else 'en'
    s,_=m.transcribe(a,language=lang,beam_size=5,vad_filter=True,condition_on_previous_text=False)
    text=' '.join(q.text.strip() for q in s)
    if len(text)<40:print(i,'NO SPEECH');continue
    json.dump({'text':text[:8000],'at':now()},open(f'words/{i}.json','w'),ensure_ascii=False)
    print(i,lang,'song used' if (x.get('musicInfo') or {}).get('uses_original_audio') is False else 'own sound',text)
