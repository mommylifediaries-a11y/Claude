"""Turn collected videos + notes into app files. build_feed.py NAME SLUG COVERDIR yt.json notes.txt [narro.json notes2.txt]
notes: topic|gist|why;why   notes2: hook|topic|gist|why;why"""
import json,re,base64,sys,subprocess
feed,slug,cov,yt,yn=sys.argv[1:6];O=json.load(open(yt));N=open(yn).read().strip('\n').split('\n');assert len(O)==len(N),(len(O),len(N))
date='-'.join(slug.split('-')[:3]);items={};st={}
def clean(t):
    t=re.sub(r'#\w+','',t);t=re.sub(r'[\U0001F000-\U0001FAFF\u2600-\u27BF\uFE0F\u200d\u2B00-\u2BFF]','',t);t=re.sub(r'\|\s*(Prashant Kirad|Ashu Sir|Soujanya Parenting Coach|Dr\.? Arpit Gupta|In Telugu|Parenting Tips by Soujanya Parenting Coach)\s*(?=\||$)','',t);return re.sub(r'\s+',' ',t).strip(' .|-')
def cap(t): return re.sub(r'\+?\d[\d -]{8,}\d|\S+@\S+\.\w+','',re.sub(r'https?://\S+','',t))[:1800]
for x,n in zip(O,N):
    topic,gist,why=n.split('|')
    items[x['id']]=dict(feed=feed,site='youtube',account=x['account'],channel=x['channel'],url=x['url'],date=x['date'],caption=cap(x['title']+'\n'+x['desc']),hook=clean(x['title']),gist=gist,topic=topic,why=[w for w in why.split(';') if w],type=x['type'],cover=slug)
    st[x['id']]={k:x[k] for k in('views','likes') if x[k]}
if len(sys.argv)>6:
    L=json.load(open(sys.argv[6]));M=open(sys.argv[7]).read().strip('\n').split('\n');assert len(L)==len(M),(len(L),len(M))
    for x,n in zip(L,M):
        hook,topic,gist,why=n.split('|');w,h=map(int,subprocess.run(['ffprobe','-v','error','-show_entries','stream=width,height','-of','csv=p=0',f"{cov}/{x['id']}.jpg"],capture_output=True,text=True).stdout.strip().split(','))
        items[x['id']]=dict(feed=feed,account=x['account'],url=x['url'],date=x['date'],caption=cap(x['caption']),hook=hook,gist=gist,topic=topic,why=[w for w in why.split(';') if w],type='Reel' if h/w>1.6 else 'Post',cover=slug)
json.dump(dict(date=date,feed=feed,items=items),open(f'days/{slug}.json','w'),ensure_ascii=False)
json.dump({i:'data:image/jpeg;base64,'+base64.b64encode(open(f'{cov}/{i}.jpg','rb').read()).decode() for i in items},open(f'packs/{slug}.json','w'))
Y=json.load(open('stats/youtube.json'));Y['items'].update(st);json.dump(Y,open('stats/youtube.json','w'));print(feed,len(items))
