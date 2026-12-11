# Foresee video pipeline

Everything needed to render a Foresee social video, kept here so a fresh
session can rebuild it if the working container has been recycled.

## Restore

    git clone --depth 1 https://github.com/Christocentric1/foresee-media /home/claude/foresee-media
    mkdir -p /home/claude/foresee_v1
    cp /home/claude/foresee-media/pipeline/* /home/claude/foresee_v1/

## Speech model (not stored here, about 120 MB)

    pip install --break-system-packages piper-tts
    cd /home/claude/foresee_v1 && mkdir -p voices/m2
    curl -sSL -o v.tgz https://github.com/rhasspy/piper/releases/download/v0.0.2/voice-en-us-libritts-high.tar.gz
    tar -xzf v.tgz -C voices/m2

## The voice

Speaker **150** of `en-us-libritts-high`, chosen by the founder from a blind
audition of six candidates on 6 Dec 2026. It is the default in
`make_voice.py`; pass a different id only if the founder asks.

`make_voice.py` masters the narration after synthesis: high-pass at 75 Hz,
gentle compression, a dip at 250 Hz, a lift at 4.2 kHz, and EBU R128
loudness normalisation to -16 LUFS. This is most of what separates produced
narration from raw TTS. The mastered file is trimmed or padded back to the
exact original sample count, because `timings.js` is built from the raw
marks and any length change would drift the captions.

Only GitHub and the package registries are reachable from this container.
Hugging Face, ElevenLabs and HeyGen are all refused by the egress policy, so
voice cloning cannot run here.

## Daily copy

Near the top of `scene.html`, between the DAILY COPY markers:

    const HEAD = ["A BACKDOOR","THAT MOVES","HOST TO HOST"];
    const SRC  = "The Hacker News &nbsp;&middot;&nbsp; 4 Dec 2026";

These two drive both the cover frame and scene 1, so the headline and the
source chip are edited in one place. A headline too wide for the measure
shrinks itself; keep it to three short lines for the strongest thumbnail.

## Render

    python3 -I make_voice.py 150 narration.wav
    python3 -I build_timings.py narration.json
    python3 -I capture_dual.py out-4k.mp4 upload-1080.mp4 narration.wav

`capture_dual.py` writes the 4K master and the 1080 upload copy in a single
pass. `capture.py` is the older single-output renderer, kept as a fallback.

Always check the result decodes before publishing - a file can have a valid
container and a corrupt video stream:

    ffmpeg -v error -i upload-1080.mp4 -f null -

## The cover frame, and why it is as long as it is

The video opens on a held cover card, scene `s0`, for `COVER` seconds
(1.90, set in `build_timings.py`). It is full-bleed navy-to-blue with the
headline reversed out in white.

Platforms pick a video's thumbnail themselves. Some take frame zero, some
the frame at one second, some a frame a fixed percentage in. The cover is
held long enough that every early sampling point lands on it.

Scene 1 was also sped up so the window straight after the cover is never
near-empty. Before that change the stretch from 0.9s to 2s was 62% blank
white, which is what a thumbnail grabber would have picked up. Check it
after any edit:

    for t in 0 0.5 1.0 1.5 1.85; do
      ffmpeg -v error -ss $t -i upload-1080.mp4 -frames:v 1 -y /tmp/f_$t.png
    done

Frames up to 1.85 should be the dark cover. Never publish a video whose
early frames are blank white.

`make_voice.py` holds 1.90s of lead-in silence to match `COVER`. If you
change one, change the other to the same value or the cover and the
narration will drift apart.

When posting, also pass `thumbnailOffset: 300` on the Buffer video asset.

## Brand

Blue `#2E85DE`, navy `#0C1B2C`, Inter, the logo files in this folder.
Sampled from the supplied logo, not guessed.

## ElevenLabs narration (preferred, added 11 Dec 2026)

The founder added ElevenLabs for voice quality. The ElevenLabs connector
generates the narration; the container then downloads the file.

1. Write the day's script as `phrases.json`: `[[text, scene, gap], ...]`,
   at least 9 phrases, scenes s1..s8 (same shape as PHRASES in make_voice.py).
2. ElevenLabs `creative_generate_speech`: model `eleven_v4`, the chosen
   voice_id, `generations_count` 1, prompt = all phrase texts joined with spaces.
   Call `creative_get_flow_run_status` until complete; save `media[0].words`
   to `words.json` and download `media[0].url` to `elevenlabs.mp3`.
3. `python3 -I voice_elevenlabs.py elevenlabs.mp3 words.json phrases.json narration.wav`
4. `python3 -I build_timings.py narration.json`, then render as usual.

The download needs `elevenlabsusercontent.com` allowed in the account's
network settings. If ElevenLabs is unavailable for any reason (host blocked,
out of credits, connector missing), fall back to Piper: with `phrases.json`
present, `python3 -I make_voice.py 150 narration.wav` reads the same script.
A post never waits on ElevenLabs.

## Covers (added 11 Dec 2026)

Every video gets its own cover, never the same twice. Each run asks HeyGen
`create_image` (model gpt-image-2.6, 9:16) for a fresh cover in that day's cover
style, downloads it, checks the spelling of every word on it, and passes it to
`finish_heygen.py` as the 5th argument. The cover fills the first 0.8 s and fades,
so posting with thumbnailOffset 300 makes it the thumbnail everywhere.
`make_cover.py` is the offline fallback if image generation fails.
