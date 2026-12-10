# Even out faces (you / Mummy ji) toward scenes 5 and 7, skin only, and soften shine. Writes params.json.
import json, facemeas as M
P = json.load(open('params.json'))
JOBS = {1: ('you', None, 71, 49, 0), 4: ('you', 49, None, None, .5), 6: ('you', 50, 71, None, 0), 10: ('you', 45, 75, None, 0),
        3: ('mom', None, 65, 43, .5), 12: ('mom', None, 65, 43, .5), 8: ('mom', 42, None, None, 0), 9: ('mom', 42, None, None, 0), 13: ('you', None, None, None, .5)}
def bis(s, who, key, idx, tgt, lo, hi):
    p = P[str(s)]
    for _ in range(9):
        p[key] = (lo + hi) / 2
        if M.run(P, [s])[s][who][idx] < tgt: lo = p[key]
        else: hi = p[key]
for s, (who, tY, tW, tS, sh) in JOBS.items():
    p = P[str(s)]
    for k in ('skY', 'skW', 'skS', 'shine'): p.pop(k, None)
    before = M.run(P, [s])[s]
    if sh: p['shine'] = sh
    if tW: bis(s, who, 'skW', 1, tW, -.12, .12)
    if tS: bis(s, who, 'skS', 2, tS, .8, 1.3)
    if tY: bis(s, who, 'skY', 0, tY, -.2, .25)
    after = M.run(P, [s])[s]
    f = lambda r: ' '.join(f"{w} Y{v[0]:.0f} W{v[1]:.0f} S{v[2]:.0f} sh{v[3]:.1f}" for w, v in r.items())
    print(f"face {s:2}: {f(before)}  ->  {f(after)}", flush=True)
    json.dump(P, open('params.json', 'w'), indent=1)
