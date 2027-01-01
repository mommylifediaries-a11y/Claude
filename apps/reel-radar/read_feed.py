"""Read every Narro feed in feeds.json and print its reels as JSON lines. Usage: python3 read_feed.py"""
import json,re,sys,os,urllib.request,xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
here=os.path.dirname(os.path.abspath(__file__))
def items(raw,feed):
    for i in ET.fromstring(raw).iter('item'):
        g=lambda t:(i.findtext(t) or '').strip()
        m=re.search(r'instagram\.com/(?:p|reel|reels)/([\w-]+)',g('link'))
        if not m: continue
        a=re.match(r'@([\w.]+):',g('title'))
        e=i.find('enclosure')
        yield dict(id=m[1],feed=feed,account=a[1] if a else '',name=g('{http://purl.org/dc/elements/1.1/}creator'),url=g('link'),date=parsedate_to_datetime(g('pubDate')).strftime('%Y-%m-%dT%H:%M:%SZ'),caption=g('description')[:2500],cover=e.get('url') if e is not None else '')
if __name__=='__main__':
    C=json.load(open(here+'/feeds.json'));seen=set()
    for f in C['feeds']:
        try: raw=urllib.request.urlopen(urllib.request.Request(f['url'],headers={'User-Agent':'Mozilla/5.0'}),timeout=40).read()
        except Exception as e: print('FAILED',f['name'],f['url'],e,file=sys.stderr);continue
        for x in items(raw,f['name']):
            if x['id'] in seen: continue
            seen.add(x['id']);x['feed']=C['account_category'].get(x['account'],x['feed']);print(json.dumps(x,ensure_ascii=False))
