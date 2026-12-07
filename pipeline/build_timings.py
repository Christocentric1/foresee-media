import json, sys
d = json.load(open(sys.argv[1])); m = d["marks"]; DUR = d["duration"]
caps = [[p["start"]-0.08, p["end"]+0.12, p["text"]] for p in m]
order, starts = [], {}
for p in m:
    if p["scene"] not in starts:
        starts[p["scene"]] = p["start"]; order.append(p["scene"])
COVER = 1.90                      # cover frame holds [0, COVER); thumbnailOffset points inside it
scenes = [[0.0, COVER, "s0"]]
for i, s in enumerate(order):
    a = COVER if i == 0 else starts[s] - 0.26
    b = DUR if i == len(order)-1 else starts[order[i+1]] - 0.26
    scenes.append([round(a,3), round(b,3), s])
def at(idx, frac):
    p = m[idx]; return round(p["start"] + (p["end"]-p["start"])*frac, 3)
cues = [at(6,0.42), at(6,0.76), at(7,0.07), at(7,0.33), at(7,0.63)]
T = {"duration": DUR, "cover": COVER, "caps": caps, "scenes": scenes, "cues": cues,
     "hub": round(m[6]["start"]+0.15,3), "converge": m[8]["start"],
     "s8": starts["s8"]}
open("timings.js","w").write("window.T=" + json.dumps(T) + ";\n")
print("duration", DUR)
print("scenes", scenes)
print("cues", cues, "converge", T["converge"])
