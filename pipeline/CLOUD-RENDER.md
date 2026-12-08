# Render a narrated Exposure video

Copy `exposure.html` and its approved demo-only `timings.js` into the same directory in the Cloud job. Synthesize the matching narration separately and save it as a WAV. Use Python 3 with Playwright and Chromium, plus FFmpeg with H.264 and AAC support.

```bash
python3 pipeline/capture_exposure.py \
  --template render/exposure.html \
  --narration render/narration.wav \
  --output render/exposure.mp4
```

The renderer checks the template, captions, scene transitions, and narration before encoding. It checks each frame for clipping and fully decodes the result before replacing the output. Review the finished video with sound before posting. If the job already has a system Chrome executable, pass its actual path as `--chromium`.
