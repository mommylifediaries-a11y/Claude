import json, re, sys, difflib
sys.path.insert(0, '/tmp/claude-0/s/277133981846/scratchpad/reel2')
src = open('/tmp/claude-0/s/277133981846/scratchpad/reel2/capspec.py').read()
DISP = eval(src[src.index('DISP = [') + 7: src.index(']\nassert') + 1])
LEAD = .6
TAKE = sys.argv[1]
WW = json.load(open(TAKE + '.words.json'))
NUM = {'33': 'तैंतीस', '3306': 'तीनहजारतीनसौछह', '8': 'आठ', '11': 'ग्यारह', '12': 'बारह', '6': 'छह', '3': 'तीन', '2': 'दो', '15': 'डेढ़', 'Part': 'पार्ट', '1': 'एक'}
def norm(w):
    w = re.sub(r'[,।!?…“”‘’\.\-–]', '', w)
    w = NUM.get(w, w)
    w = re.sub(r'[़्ँंःॅ]', '', w)
    return w.replace('ऋ', 'रि').replace('ृ', 'ि').replace('ञ', 'ग').replace('ज्ञ', 'ग्य').replace('ष', 'श').replace('ड़', 'ड').replace('ढ़', 'ढ')
# whisper chars with times
wc, wt_ = [], []
for w, a, b in WW:
    n = norm(w)
    for k, ch in enumerate(n): wc.append(ch); wt_.append(a + (b - a) * k / max(1, len(n)))
# script words
SW = []
for i, txt in enumerate(DISP):
    for w in txt.split():
        if w == '–': continue
        SW.append([i, w, norm(w)])
sc, owner = [], []
for j, (_, _, n) in enumerate(SW):
    for ch in n: sc.append(ch); owner.append(j)
sm = difflib.SequenceMatcher(None, sc, wc, autojunk=False)
st = [None] * len(SW); en = [None] * len(SW)
for a, b, size in sm.get_matching_blocks():
    for k in range(size):
        j, t = owner[a + k], wt_[b + k]
        if st[j] is None: st[j] = t
        en[j] = t
# interpolate missing
known = [j for j in range(len(SW)) if st[j] is not None]
print('matched', len(known), 'of', len(SW), 'ratio', round(sm.ratio(), 3))
for j in range(len(SW)):
    if st[j] is None:
        p = max([k for k in known if k < j], default=None); q = min([k for k in known if k > j], default=None)
        a = en[p] if p is not None else 0; b = st[q] if q is not None else a + .5
        st[j] = en[j] = a + (b - a) * .5
# word end: ensure at least start + .15
for j in range(len(SW)): en[j] = max(en[j] + .12, st[j] + .18)
T = []
for i in range(len(DISP)):
    js = [j for j in range(len(SW)) if SW[j][0] == i]
    T.append([round(st[js[0]] + LEAD, 3), round(en[js[-1]] + LEAD, 3)])
for i, x in enumerate(T): print(i, x, DISP[i][:40])
KEY = ['33', 'करोड़', 'एक', 'प्राण', 'कोटि', 'सिर', 'गिर', 'जाएगा', 'शाकल्य', 'याज्ञवल्क्य', '3,306', 'डेढ़', 'प्रकार', 'बृहदारण्यक', 'उपनिषद', 'Part', '2', '6', '3', '8', '11', '12', 'वसु', 'रुद्र', 'आदित्य', 'इंद्र', 'प्रजापति', 'सवाल']
core = lambda w: re.sub(r'[,।!?…“”‘’]', '', w)
chunks = []
for i in range(len(DISP)):
    js = [j for j in range(len(SW)) if SW[j][0] == i]
    cur, groups = [], []
    for j in js:
        if cur and (len(cur) >= 3 or sum(len(SW[x][1]) for x in cur) + len(SW[j][1]) > 18): groups.append(cur); cur = []
        cur.append(j)
    if cur: groups.append(cur)
    for gp in groups:
        chunks.append(dict(ph=i, words=[SW[j][1] for j in gp], times=[round(st[j] + LEAD, 3) for j in gp], keys=[core(SW[j][1]) in KEY for j in gp]))
for c, n in zip(chunks, chunks[1:] + [None]):
    pe = T[c['ph']][1] + .35
    c['end'] = round(min(n['times'][0], pe) if n else pe, 3)
dur = float(sys.argv[2])
TOTAL = round(LEAD + dur + 1.6, 3)
json.dump(dict(times=T, total=TOTAL, lead=LEAD), open('timing.json', 'w'))
json.dump(chunks, open('chunks.json', 'w'), ensure_ascii=False)
open('../reel3/data.js', 'w').write('const T=' + json.dumps(T) + ';const TOTAL=' + str(TOTAL) + ';const CH=' + json.dumps(chunks, ensure_ascii=False) + ';')
print('TOTAL', TOTAL)
