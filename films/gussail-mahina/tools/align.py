"""Turns the local word timings (vo-take1-words.json, from tools/words.py, faster-whisper on this machine)
into reel/words.js: for every beat, one time per caption word.
Usage: python3 tools/align.py"""
import json, re, subprocess, os
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
VO = os.path.join(ROOT, "reel/audio/vo-take1.mp3")
W = json.load(open(os.path.join(ROOT, "reel/audio/vo-take1-words.json")))
# words the recogniser skipped (times read from the pauses around them)
W += [{"t": "छठे", "s": 47.63, "e": 47.95}, {"t": "नंबर", "s": 47.95, "e": 48.25}, {"t": "पर", "s": 48.25, "e": 48.48}, {"t": "जनवरी", "s": 48.81, "e": 49.44},
      {"t": "पाँचवें", "s": 55.01, "e": 55.4}, {"t": "नंबर", "s": 55.4, "e": 55.68}, {"t": "पर", "s": 55.68, "e": 55.9}, {"t": "मई", "s": 56.25, "e": 56.64}]
W.sort(key=lambda w: w["s"])
# pauses: a word that "starts" inside a pause really starts at its end
out = subprocess.run(["ffmpeg", "-hide_banner", "-i", VO, "-af", "silencedetect=noise=-38dB:d=0.18", "-f", "null", "-"], capture_output=True, text=True).stderr
st = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", out)]
en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", out)]
for w in W:
    for a, b in zip(st, en):
        if a - 0.1 <= w["s"] < b: w["s"] = round(b, 3)
    w["e"] = max(w["e"], w["s"] + 0.08)
# first recognised word of each beat (text, approximate time)
START = {"h1": 0.0, "h2": 3.5, "h3": 6.0, "r12a": 11.82, "r12b": 15.62, "r11a": 18.76, "r11b": 21.88, "r10a": 24.04, "r10b": 27.62,
         "r9a": 30.04, "r9b": 33.84, "r8a": 35.58, "r8b": 39.74, "r7a": 41.96, "r7b": 45.28, "r6a": 47.63, "r6b": 51.12, "r5a": 55.01,
         "r5b": 59.9, "r4a": 61.58, "r4b": 66.78, "r3a": 68.32, "r3b": 72.54, "r2a": 75.0, "r2b": 79.28, "r1pre": 81.18, "r1a": 82.96,
         "r1b": 83.96, "r1c": 86.42, "r1d": 87.96, "c1": 90.86, "c2": 94.06}
beats = re.findall(r'id:"([^"]+)".*?vo:"([^"]+)"', open(os.path.join(ROOT, "beats.js")).read(), re.S)
idx = lambda t: min(range(len(W)), key=lambda i: abs(W[i]["s"] - t) if W[i]["s"] <= t + 0.7 else 99)
starts = []
for bid, _ in beats:
    t = START[bid]; i = next(i for i, w in enumerate(W) if abs(w["s"] - t) < 0.05 or (w["s"] > t - 0.05 and w["s"] < t + 0.7))
    starts.append(i)
starts.append(len(W))
res, report = {}, []
for k, (bid, vo) in enumerate(beats):
    ws = W[starts[k]:starts[k + 1]]
    toks = [x for x in vo.split() if x != "–"]
    n, m = len(toks), len(ws)
    res[bid] = [{"t": ws[min(m - 1, round(j * (m - 1) / max(1, n - 1)))]["s"] if n != m else ws[j]["s"],
                 "e": ws[min(m - 1, round(j * (m - 1) / max(1, n - 1)))]["e"] if n != m else ws[j]["e"], "txt": toks[j]} for j in range(n)]
    report.append(f"{bid}:{n}/{m}@{ws[0]['s']}")
json.dump(res, open(os.path.join(ROOT, "reel/words.json"), "w"), ensure_ascii=False)
open(os.path.join(ROOT, "reel/words.js"), "w").write("window.BW=" + json.dumps(res, ensure_ascii=False) + ";\nwindow.VO_END=" + str(W[-1]["e"]) + ";\n")
print(" ".join(report)); print("end", W[-1]["e"])
