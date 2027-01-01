"""Turn finished transcripts from this session's log into words/<id>.json for the app (no tool calls, no cost).
Usage: save_words.py SESSION.jsonl [skip ids...]"""
import json,re,sys,os,datetime
s=open(sys.argv[1],errors='ignore').read();skip=set(sys.argv[2:]);n=0
for m in re.finditer(r'\{(?:\\)+"videoId(?:\\)+":.*?_credits(?:\\)+":\{(?:\\)+"used(?:\\)+":\d+\}\}',s):
    t=m.group(0)
    while '\\"videoId' in t:
        t=json.loads('"'+t+'"') 
    d=json.loads(t,strict=False);i=d['videoId'];f=f'words/{i}.json'
    if i in skip or os.path.exists(f):continue
    x=re.sub(r'\s+',' ',re.sub(r'\[(?:\d+:\d\d(?::\d\d)?|संगीत|Music)\]',' ',d['transcription'])).strip()
    json.dump({'text':x,'at':datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')},open(f,'w'),ensure_ascii=False);n+=1;print(i,len(x),x[:50])
print(n,'saved')
