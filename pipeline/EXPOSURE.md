# Foresee Exposure video template

[exposure.html](exposure.html) renders a vertical sequence with a selected asset, its evidence, an owner and fix for review, and a brief Foresee end card. The official logo is embedded. The console is illustrative and always labeled as demo data. Open the HTML alone to preview the built-in example.

## Daily render input

Copy the HTML into the render job's working directory. Write a sibling `timings.js` containing the synthetic case and captions. Use a reserved example hostname and synthetic values throughout. Confirm the evidence and recommended fix against the current Foresee capability, and describe actions as recommendations for human review. An observed TCP service supports a reachability claim. It does not by itself establish an exploitable flaw or a completed remediation.

```js
window.FORESEE_EXPOSURE_TIMINGS = { evidence: 6, review: 14, close: 22, end: 24 };
window.FORESEE_EXPOSURE = {
  copy: {
    asset: "admin-gateway.example.com",
    assessmentStatus: "Assessed with findings",
    externalAssessment: "Reachable from outside",
    serviceShort: "HTTPS :443",
    service: "443/tcp · HTTPS",
    evidence: "HTTPS responded on TCP 443",
    owner: "Platform Security",
    finding: "Public HTTPS on admin gateway",
    remediation: "Restrict admin access to the VPN or approved networks."
  },
  captions: [
    { start: 0.4, end: 5.6, text: "Start with one gateway that answers from outside." },
    { start: 6.2, end: 13.2, text: "The assessment recorded an HTTPS response on TCP 443." },
    { start: 14.2, end: 21.4, text: "Platform Security reviews the recommended access restriction." }
  ]
};
```

The four timing values are start times in seconds, with `end` setting the duration. The opening starts at zero. Round times to the nearest frame when convenient. Captions have absolute, non-overlapping start and end times, with a maximum of 84 characters per cue. For a narrated cut, generate those times from the final narration and mux the audio after rendering. The template draws captions and has no audio playback. For another documented Foresee module, override the optional title, field labels, and panel labels in the HTML configuration. Keep the same sample record through all three scenes and describe each field according to the verified product workflow.

## Visual design

White canvas, Foresee wordmark + headline mix on the opening beat, light cards for synthetic evidence (no dark faux-console). Logo embedded from `public/brand/foresee-logo-light-20261024.svg` for on-white use.

## Frame capture

Local render (Chrome via Playwright + ffmpeg):

```bash
NODE="/Users/frankgomenti/Library/Application Support/Cursor/User/globalStorage/anysphere.cursor-agent-worker/agent-cli/.local/share/cursor-agent/versions/2026.12.04-3564be9/node"
cd "/Users/frankgomenti/Documents/ChatGPT/Foresee/video-preview/pipeline"
"$NODE" render-exposure.mjs "../foresee-exposure-2026-12-08-1200-ready.mp4"
"$NODE" contact-sheet.mjs
```

- Set the browser viewport to **1080 × 1920** at device scale factor **1** and film at **30 fps**. Run the HTML in the renderer's local working directory.
- Wait for `window.FORESEE_READY === true`, `document.fonts.ready` and the logo images to decode. Check `window.foreseeRender.externalConfig === true` in scheduled runs so a missing sidecar cannot produce the built-in preview.
- Call `window.seek(frameIndex / 30)` before capturing each frame. The duration comes from `window.foreseeRender.duration`. At 24 seconds capture frames 0–719. Never rely on playback time.
- Check `window.foreseeRender.checkLayout()` after seeking to the middle of each of the four scenes and to each caption cue. Treat returned warnings, failed initialization, missing frames or an invalid video as a failed render. Review a decoded frame from each beat for phone readability.
- The render stage produces a visual track only. Export the final MP4 and add a properly licensed narration track if the campaign calls for one. Keep narration scripts, private context, template source and credentials out of the public video-hosting repository.
