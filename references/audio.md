# Voice and kitchen sound

With Wayne, open with ‘Today, Wayne still cooks alone.’ when time permits. When Sherry is selected, they cook together. Sherry opens with “Today, Wayne didn't cook alone.” In the same deadpan voice, she closes with two lines. She says “I cook.” After a 0.5-second pause, she says “Wayne does the dishes.” Cache the opening and each closing line separately by text and voice. Measure the gap from the end of the word “cook” to the onset of “Wayne” in the final mix. Account for any silence already in the clips. The example below uses Wayne. Check the private series library for a matching standalone opening before synthesis. Measure the full recording at 1× and leave a breath before the first cooking cue. If needed, extend the preview with one or more highlights copied from the ending. Write the remaining lines against the locked cut. Put the independent performances in a private work directory. For example, a cue plan for a new episode might start with:

```json
[
  {"id": "open", "text": "Today, Wayne still cooks alone."},
  {"id": "pan", "text": "Hear that? That's the spatula catching the edge."}
]
```

Choose the account owner's authorized English voice. In Wayne's installation, resolve his existing professional clone using the local ElevenLabs configuration. Check voice identity and category before live generation. Set `ELEVENLABS_VOICE_ID` and `ELEVEN_MODEL_ID` locally. The default is standard `eleven_v4`. Keep the API key in the process environment. Preserve private settings outside the checkout.

```sh
python3 scripts/voice.py plan.json work/voices
# After authorization for this episode, generate only missing performances.
python3 scripts/voice.py plan.json work/voices --generate
```

Each request contains only the words belonging to one independently placed segment. Emotion tags are optional and follow the selected model's support. A spoken pair like “It fits. Just barely.” can stay in one performance. Cache identity includes the voice, text, model, settings and output format; shifting a clip later does not consume credits. An ambiguous submission stays on disk for history reconciliation.

## Placement and music

1. Decode each verified clip to 48 kHz PCM. Place the entire performance at its intended start on the edited timeline. Preserve the first and last consonants, breaths and the quiet on either side. If a reading feels hurried, audition a small pitch-preserving adjustment (the reference revision used `atempo=0.93`), **then** time the subtitles against it. Fit a long line by rewriting or moving it into a natural opening. Keep a per-episode cue sheet with start, end, spoken text and clip.
2. For regular Cook Alone in China episodes, reuse the original Eleven Music nylon guitar and pipa track from Egg Fried Rice. Wayne reserves Kitchen Groove for his separate one-minute-or-shorter cooking format. Check the exported mix against the selected master and listen during a voice cue and a cooking-only interval. For an explicitly requested new score, use Eleven Music's compose endpoint (`POST /v1/music`) with `force_instrumental=true`, an explicit duration and a private receipt. The reference used a 48-second original with sparse nylon guitar and pipa, no vocals or cooking effects. For a loop, select compatible musical beats, crossfade and listen across each join. Fade the ending. Reuse an approved score for revisions. Avoid laying a second score over existing source music.
3. Mix cooking sounds on the same edit timeline as the picture. Sample loops and quiet shots as well as speech. The reference used original sound at −11 dB relative to its source and music at −19 dB relative to its master, with gentle ducking of the room sound during narration. Incoming levels vary; set gain by checking the mix. Preserve stereo ambience and use a centered voice. Export a complete AAC mix of the exact picture duration.
4. Extract **each spoken window from the final MP4**, including adjoining quiet; check first word, last word, and any stray syllable. Check what happens at both sides of every former cut when reusing a continuous take. Inspect source waveform and use the silence between words; character timings are only a locator. A transcript can report the right sequence even when the next word starts in the previous clip. If there is no clean pause, use a separate take. Compare every caption with the actual words. Save source/cue/mix receipts and actual reported charges in the private episode project.

For installations with a private `~/.config/cook-alone-in-china/voice.env`, load its voice and model selection into the production process. Resolve the API key using the host’s existing credential setup. The skill repository never needs a copy.
