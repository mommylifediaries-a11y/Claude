"""One small, slow check of public views on Instagram's embed pages (no login). Usage: python3 check_views.py [--pick]
Reads at most 20 posts, 8-14 s apart, completing one creator at a time (6 newest reels each), and adds them to stats/latest.json.
Exit 3 = Instagram refused: stop, do not retry in the same run or work around it (no other address, login or disguise)."""
import sys,re,json,time,random,subprocess,glob,os
from collections import defaultdict
os.chdir(os.path.dirname(os.path.abspath(__file__)))
st=json.load(open('stats/latest.json'));I=st['items'];A=defaultdict(list)
for f in glob.glob('seed/*.json'):
    p=json.load(open(f))
    if 'account' in p and p['type']=='Reel': A[p['account']].append((p['date'],os.path.basename(f)[:-5]))
todo=[]
for a,l in sorted(A.items(),key=lambda x:-sum('views' in I.get(i,{}) for _,i in x[1])):
    if len(l)>=5: todo+=[i for _,i in sorted(l,reverse=True)[:6] if i not in I]
print('still to read:',len(todo));todo=todo[:20]
if '--pick' in sys.argv: print(todo);sys.exit()
n=0
for i in todo:
    r=subprocess.run(['curl','-sL','-m','25','-A','Mozilla/5.0','-w','\n%{http_code} %{url_effective}',f'https://www.instagram.com/reel/{i}/embed/captioned/'],capture_output=True,text=True,errors='ignore').stdout
    t,_,e=r.rpartition('\n')
    if e[:3] in('429','401','403') or '/accounts/login' in e: print('REFUSED',e[:60],'after',n);sys.exit(3)
    t=t.replace('\\','');x={'at':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())}
    for k,p in dict(views=r'"video_view_count":(\d+)',likes=r'"edge_liked_by":\{"count":(\d+)',comments=r'"edge_media_to_(?:parent_)?comment":\{"count":(\d+)').items():
        m=re.search(p,t)
        if m and (k!='likes' or int(m[1])): x[k]=int(m[1])
    I[i]=x;st['at']=x['at'];json.dump(st,open('stats/latest.json','w'));n+='views' in x
    time.sleep(random.uniform(8,14))
print('read',len(todo),'with views',n)
