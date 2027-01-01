"""Collect YouTube channels (latest 15 each) with covers. Usage: python3 add_youtube.py OUTDIR <feeeed list link or channel ids...>
Writes OUTDIR/yt.json and OUTDIR/<id>.jpg, and prints one line per video."""
import sys,re,json,html,subprocess,concurrent.futures as cf,os
out=sys.argv[1];os.makedirs(out,exist_ok=True);ids=[]
curl=lambda u:subprocess.run(['curl','-sL','-m','30','-A','Mozilla/5.0',u],capture_output=True,text=True,errors='ignore').stdout
for a in sys.argv[2:]: ids+=re.findall(r'channel_id=([\w-]+)',curl(a)) if a.startswith('http') else [a]
O=[]
for c in dict.fromkeys(ids):
    s=curl('https://www.youtube.com/feeds/videos.xml?channel_id='+c);ch=html.unescape((re.findall('<title>([^<]*)',s) or ['FAILED '+c])[0])
    for e in s.split('<entry>')[1:]:
        g=lambda p:(re.findall(p,e,re.S) or [''])[0]
        u=g('link rel="alternate" href="([^"]*)')
        O.append(dict(id=g('<yt:videoId>([^<]*)'),account=ch,channel='https://www.youtube.com/channel/'+c,url=u,date=g(r'<published>([^<]*)')[:19]+'Z',title=html.unescape(g('<title>([^<]*)')),desc=html.unescape(g('<media:description>([^<]*)'))[:2500],views=int(g(r'views="(\d+)') or 0),likes=int(g(r'starRating count="(\d+)') or 0),type='Short' if '/shorts/' in u else 'Video'))
O.sort(key=lambda x:(x['account'],x['date']),reverse=True)
def dl(x):
    raw=f"{out}/raw_{x['id']}"
    for n in (['oardefault'] if x['type']=='Short' else ['mqdefault'])+['hqdefault']:
        if subprocess.run(['curl','-s','-m','25','-o',raw,'-w','%{http_code}',f"https://i.ytimg.com/vi/{x['id']}/{n}.jpg"],capture_output=True,text=True).stdout=='200':
            subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-f','image2','-i',raw,'-vf','scale=360:-2','-q:v','5','-update','1',f"{out}/{x['id']}.jpg"]);os.remove(raw);return 1
    return 0
print('covers',sum(cf.ThreadPoolExecutor(8).map(dl,O)),'of',len(O))
json.dump(O,open(out+'/yt.json','w'),ensure_ascii=False)
for i,x in enumerate(O):print(i,x['account'],x['date'][:10],x['type'][0],x['views'],x['likes'],'|',x['title'][:110],'|',re.sub(r'https?://\S+|\s+',' ',x['desc'])[:200])
