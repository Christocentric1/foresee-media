"""Turn an ElevenLabs narration into the pipeline's narration.wav + narration.json.

Usage:
    python3 -I voice_elevenlabs.py elevenlabs.mp3 words.json phrases.json narration.wav

elevenlabs.mp3  the content_url download from creative_generate_speech
words.json      the "words" array from creative_get_flow_run_status (media[0].words)
phrases.json    [[text, scene, gap], ...] - the day's script, the same phrases and
                scene labels s1..s8 that make_voice.py uses (at least 9 phrases,
                because build_timings.py reads marks 6, 7 and 8)

Writes narration.wav (mono 16-bit, 1.90 s cover lead-in, mastered, sample count
held) and narration.json in exactly the format build_timings.py expects, so
everything downstream is unchanged.
"""
import sys, json, wave, subprocess, os, re
import numpy as np

MP3, WORDS, PHRASES, OUT = sys.argv[1:5]
LEAD, TAIL, SR = 1.90, 0.45, 24000

phrases = json.load(open(PHRASES))
words = [w for w in json.load(open(WORDS)) if w.get("type", "word") == "word"]
if len(phrases) < 9:
    sys.exit("phrases.json needs at least 9 phrases (build_timings.py reads marks 6-8)")

# Decode the ElevenLabs audio to mono 16-bit PCM.
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", MP3, "-f", "s16le", "-ac", "1",
                      "-ar", str(SR), "-"], capture_output=True, check=True).stdout
speech = np.frombuffer(raw, dtype=np.int16)
speech_dur = len(speech) / SR

# Map each phrase onto the word timings, in order.
norm = lambda s: re.sub(r"[^a-z0-9']", "", s.lower())
marks, wi, aligned = [], 0, True
for text, scene, *_ in phrases:
    toks = [t for t in text.split() if norm(t)]
    seg = words[wi:wi + len(toks)]
    if len(seg) != len(toks) or [norm(w["text"]) for w in seg] != [norm(t) for t in toks]:
        aligned = False
        break
    marks.append({"text": text, "scene": scene,
                  "start": round(LEAD + seg[0]["start"], 3),
                  "end": round(LEAD + seg[-1]["end"], 3)})
    wi += len(toks)

if not aligned:
    # Words drifted from the script (rare: numbers, acronyms read differently).
    # Fall back to timing by character share so captions still track the voice.
    print("WARNING: word alignment failed, using proportional timings")
    total = sum(len(p[0]) for p in phrases); t = 0.0; marks = []
    for text, scene, *_ in phrases:
        d = speech_dur * len(text) / total
        marks.append({"text": text, "scene": scene,
                      "start": round(LEAD + t, 3), "end": round(LEAD + t + d, 3)})
        t += d

full = np.concatenate([np.zeros(int(LEAD * SR), np.int16), speech,
                       np.zeros(int(TAIL * SR), np.int16)])
with wave.open(OUT, "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(full.tobytes())

json.dump({"speaker": "elevenlabs", "sample_rate": SR,
           "duration": round(len(full) / SR, 3), "marks": marks, "aligned": aligned},
          open(OUT.replace(".wav", ".json"), "w"), indent=1)

# Light mastering only: ElevenLabs output is already produced audio. Loudness
# to -16 LUFS so it matches earlier posts; length held so captions never drift.
tmp = OUT.replace(".wav", "-mastered.wav")
r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", OUT, "-af",
                    "highpass=f=60,loudnorm=I=-16:TP=-1.5:LRA=11,alimiter=limit=0.96",
                    "-ar", str(SR), "-ac", "1", "-c:a", "pcm_s16le", tmp])
if r.returncode == 0 and os.path.exists(tmp):
    with wave.open(tmp, "rb") as rd:
        m = np.frombuffer(rd.readframes(rd.getnframes()), dtype=np.int16)
    n = len(full)
    m = m[:n] if len(m) >= n else np.concatenate([m, np.zeros(n - len(m), np.int16)])
    with wave.open(OUT, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(m.tobytes())
    os.remove(tmp)
print(f"elevenlabs: {len(full)/SR:.2f}s, aligned={aligned} -> {OUT}")
