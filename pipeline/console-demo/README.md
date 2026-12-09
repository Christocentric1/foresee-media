# Foresee console film renderer

Use the real Foresee React console with synthetic data in the dark Tactical theme. Capture the same record for each shot. Keep these four files in one folder.

| File | Required capture |
| --- | --- |
| `assets.png` | Full asset list at 2880 × 1800 pixels |
| `evidence.png` | Same full viewport with the selected asset drawer open |
| `drawer.png` | Crop of the open drawer at 1152 × 1800 pixels |
| `coords.json` | `rowBounds` with `x`, `y`, `width`, and `height` in 1440 × 900 CSS pixels, plus `pixelRatio` set to 2 |

The camera assumes those dimensions and the Exposure drawer at the right edge. The renderer labels the console as demo data. Check that the captures contain only sample records and the narration describes the observable workflow.

## Render

Use Python 3.9 or newer with Pillow, and FFmpeg with libx264. The default Mac look uses Helvetica Neue. Linux uses installed Liberation Sans or DejaVu Sans. Override the fonts with `--regular-font` and `--bold-font`, or `FORESEE_REGULAR_FONT` and `FORESEE_BOLD_FONT`. Set `FORESEE_FFMPEG` when FFmpeg is outside your PATH.

```sh
python3 render_console_film.py --captures ./capture --stills
python3 render_console_film.py --captures ./capture
```

Both commands produce a five-frame contact sheet. The second command also renders a 1080 × 1920 H.264 picture master at 30 fps. Review the sheet for the selected record, evidence, recommendation and legibility at phone width. The default visual chapters change at 5.58 and 12.10 seconds, and the end card settles at 19.18 seconds. The cut ends at 21 seconds.

## Optional edit

Pass `--config ./episode.json` to change copy or timing. Supply up to three optional fields. Each chapter entry has five strings in order: its label, two headline lines and two caption lines. The four times are in seconds from the start of the video.

```json
{
  "chapters": [
    ["EXPOSURE OVERVIEW", "What can the", "internet reach?", "Start with the gateway", "the assessment found."],
    ["EVIDENCE TRAIL", "HTTPS", "answered.", "The external assessment", "recorded HTTPS on TCP 443."],
    ["ANALYST REVIEW", "Evidence in.", "Decision next.", "Platform Security reviews", "the recommended access restriction."]
  ],
  "closing_line": "Evidence your team can act on.",
  "times": [5.58, 12.1, 19.18, 21]
}
```

## Delivery

The picture master needs a matching approved narration track. Align the spoken lines with the scenes using the timing above or the episode config. Mux the voice into an AAC track while copying the H.264 picture track. Play the final video and verify its duration, complete decode, audible narration and clear captions before using it in the publishing workflow.
