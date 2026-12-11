import sys, wave, io, json, numpy as np
from piper import PiperVoice, SynthesisConfig

SPK = int(sys.argv[1]) if len(sys.argv) > 1 else 150   # speaker 150: the chosen voice
OUT = sys.argv[2] if len(sys.argv) > 2 else "narration.wav"
V = PiperVoice.load("voices/m2/en-us-libritts-high.onnx")

# (text, scene, pause after in seconds)
PHRASES = [
 ("Kaspersky has documented",                              "s1", 0.10),
 ("a backdoor that moves quietly between machines.",       "s1", 0.42),
 ("Its command traffic is relayed",                        "s2", 0.34),
 ("through a host you already trust.",                     "s2", 0.46),
 ("It's not where they landed.",                           "s3", 0.10),
 ("It's where they went next.",                            "s3", 0.50),
 ("Foresee watches endpoint and network,",                 "s4", 0.16),
 ("email, identity and dark web together,",                "s4", 0.16),
 ("in one console,",                                       "s4", 0.20),
 ("with every hop in the path kept as evidence.",          "s5", 0.46),
 ("AI explains the route it took, from that evidence.",    "s6", 0.44),
 ("Nothing changes without a person's approval.",          "s7", 0.52),
 ("Foresee.",                                              "s8", 0.40),
 ("Detect. Investigate. Stay in control.",                 "s8", 0.00),
]

import os
if os.path.exists("phrases.json"):          # the day's script, shared with voice_elevenlabs.py
    PHRASES = [tuple(p) for p in json.load(open("phrases.json"))]

cfg = SynthesisConfig(speaker_id=SPK, length_scale=1.06)
sr = None; chunks = []; marks = []; t = 1.90   # 1.90s lead-in: the cover frame holds here
sil = lambda s: np.zeros(int(s*sr), dtype=np.int16)

for txt, scene, gap in PHRASES:
    b = io.BytesIO()
    with wave.open(b, "wb") as w:
        V.synthesize_wav(txt, w, syn_config=cfg)
    b.seek(0)
    with wave.open(b, "rb") as r:
        if sr is None:
            sr = r.getframerate(); chunks.append(sil(1.90))
        a = np.frombuffer(r.readframes(r.getnframes()), dtype=np.int16)
    dur = len(a)/sr
    marks.append({"text": txt, "scene": scene, "start": round(t,3), "end": round(t+dur,3)})
    chunks.append(a); chunks.append(sil(gap))
    t += dur + gap

t += 0.45                      # tail
chunks.append(sil(0.45))
full = np.concatenate(chunks)
with wave.open(OUT, "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(full.tobytes())

json.dump({"speaker": SPK, "sample_rate": sr, "duration": round(len(full)/sr,3), "marks": marks},
          open(OUT.replace(".wav",".json"),"w"), indent=1)

# Master it. Broadcast chains are most of why produced narration reads as
# "clear" next to raw TTS. Length must not change or timings.js drifts, so the
# result is trimmed or padded back to the exact sample count before it lands.
import subprocess, os
CHAIN = ("highpass=f=75,"
         "acompressor=threshold=-19dB:ratio=3:attack=6:release=140,"
         "equalizer=f=250:t=q:w=1.1:g=-1.6,"
         "equalizer=f=4200:t=q:w=1.4:g=2.2,"
         "loudnorm=I=-16:TP=-1.5:LRA=11,"
         "alimiter=limit=0.96")
tmp = OUT.replace(".wav", "-mastered.wav")
r = subprocess.run(["ffmpeg","-y","-loglevel","error","-i",OUT,"-af",CHAIN,
                    "-ar",str(sr),"-ac","1","-c:a","pcm_s16le",tmp])
if r.returncode == 0 and os.path.exists(tmp):
    with wave.open(tmp,"rb") as rd:
        m = np.frombuffer(rd.readframes(rd.getnframes()), dtype=np.int16)
    n = len(full)
    m = m[:n] if len(m) >= n else np.concatenate([m, np.zeros(n-len(m), dtype=np.int16)])
    with wave.open(OUT,"wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(m.tobytes())
    os.remove(tmp)
    print("mastered, length held at", n, "samples")
else:
    print("WARNING: mastering failed, using the raw narration")

print(f"speaker {SPK}: {len(full)/sr:.2f}s -> {OUT}")
