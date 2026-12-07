"""Writes gussail-mahina.srt from reel/out/timeline.json and the captions in beats.js."""
import json, re, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
tl = json.load(open(os.path.join(ROOT, "reel/out/timeline.json")))
caps = dict(re.findall(r'id:"([^"]+)".*?cap:"([^"]+)"', open(os.path.join(ROOT, "beats.js")).read(), re.S))
ts = lambda t: "%02d:%02d:%02d,%03d" % (t // 3600, t % 3600 // 60, t % 60, round(t % 1 * 1000) % 1000)
out = []
for k, b in enumerate(tl["beats"]):
    txt = re.sub(r"[\[\]{}]", "", caps[b["id"]])
    out.append(f"{k+1}\n{ts(b['t0'])} --> {ts(b['t1'] - 0.05)}\n{txt}\n")
open(os.path.join(ROOT, "gussail-mahina.srt"), "w").write("\n".join(out))
print(len(out), "cues")
