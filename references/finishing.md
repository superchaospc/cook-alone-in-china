# Picture, covers and delivery

Run from the installed skill directory. Requires Python 3.9+, FFmpeg and FFprobe on PATH, FFmpeg with libass and libx264, and Pillow for covers. Use a separate work directory for source, edit, captions and mix.

```sh
python3 scripts/render.py source.mp4 locked-mix.m4a captions.ass work/final.mp4 --keep keep.json
python3 scripts/covers.py source.mp4 15.36 work/covers
```

- `keep.json` is a list of half-open frame ranges on the **30 fps source timeline**, after cadence conversion and before any cuts. For example, `[[0,90],[150,210]]` retains the first three seconds and seconds five through seven, giving five seconds total. For an already edited master omit `--keep`. Build the mix and subtitle cues on the resulting edit timeline. The renderer checks requested frame count, dimensions, audio duration and decoding before making the new MP4 visible. Existing outputs are preserved. Prepare VFR, rotated or HDR material for the SDR square-pixel workflow as needed.
- Use `assets/diary.ass` as the style header. Append one ASS Dialogue event per actual subtitle cue, using the spoken words with natural line breaks (`\N`). Times start at the first output video frame. Example: `Dialogue: 0,0:00:02.00,0:00:05.00,Diary,,0,0,0,,Just me in my kitchen here in China`. Keep the matching SRT in the private work folder. Inspect long captions over steam and light ingredients in the decoded MP4.
- For a native 4K60 source, 3840×2160 → centered 2880×2160 → 1440×1080 at 30 fps. Check representative frames against the edit, including the **actual last frame**. On the reference episode one phase of the 60 fps source ended on a black frame; the other ended on the plate. Reach 2:59 by editing repetitive footage when appropriate, not by speeding up all shots.
- Covers share a single decoded original frame. Pass its **source** timestamp (15.36 is an example). Inspect the narrower 9:16 crop before choosing. Use `--center 0.0…1.0` to bias both crops together. On a 720×1280 cover, the title block starts 148 px from the top. Preview both the full cover and a centered 720×1080 crop matching the observed Shorts channel card. The crop removes 100 px from each end, leaving 48 px above the title. Check all lettering, decorative rules and the cooking action at thumbnail size. If that covers the action, choose a better frame or adapt the composition for the shot. Preserve the all-caps title and 720-pixel delivery width.
- Assemble the two covers, final MP4, original source and English copy in a single episode directory. Verify the source by ffprobe and compare a revised mix with the approved one when exact reuse is expected. Keep source files, keys, voice IDs, generated audio and paid receipts outside this public repository.
