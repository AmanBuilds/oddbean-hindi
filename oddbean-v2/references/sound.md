# Music and sound effects (all synthesised by code, made for this story)

Do this only after the picture timing is LOCKED. Any later change to times in story.py means making the sound again. No sample libraries, no downloaded audio. Runs on numpy and scipy only.

## sound.json (write it in SHORT/audio/)
```json
{ "seed": 12,
  "music": { "mood": "curious", "sections": [ {"t": 0, "mood": "curious", "energy": 0.55}, {"t": 31.2, "mood": "tense", "energy": 0.35}, {"t": 36.0, "mood": "playful", "energy": 0.7} ], "under_voice_db": 7 },
  "sfx": [ {"t": 0.0, "kind": "whoosh"}, {"t": 4.13, "kind": "pop", "pitch": 1.2, "gain_db": -3} ],
  "tail": 0.25 }
```
- Plan the music from the script's five parts: hook (a clear opening colour), escalation (energy rising), pivot (drop to sparse or tense), execution (driving), resolution (the twist lands on a resolved chord, or a cold sparse ending for a haunting question). Choose moods that fit this story; a new seed for every short.
- Moods: curious, playful, tense, wonder, calm. Energy 0-1.
- Effects (kind): whoosh (opt. "up": false), swish, pop (pitch), boing (pitch), thud, impact, crash, click, tick, ding (note), chime, sparkle, splash, step (surface stone|soft), creak, rumble (dur), zap, slide_up, slide_down, drum (drum kick|snare|hat), gulp, bubble, buzz, clang, wind (dur), riser (dur).
- Put an effect on every whip and flash wipe (whoosh/swish), on the signature effect (steam: a soft hiss via wind, sparkle: sparkle, splash: splash), on impacts, on visible footsteps, and on the twist (ding, chime or a low hit). About one effect every 1.5-3 s; quick-cut clusters may have one per cut.
- Times are on the final voice clock (words.json). Take them from `S.at("word")` times (read words.json in Python and compute them; do not retype by hand).

## Make it
`python3 $SK/scripts/make_sound.py SHORT/audio/sound.json SHORT/voice/final.wav SHORT/audio`
Writes mix.wav (48 kHz stereo, voice length + tail), stems/ (voice, music, sfx) and sound_report.json. Takes a few seconds.
The mix enforces about -14.5 LUFS integrated, true peak -1 dBTP or lower, music and effects about 8-12 dB under the voice, music never closer than 6 dB to the voice while it speaks, effects at least 6 dB under the voice. `render.py video` uses `SHORT/audio/mix.wav` automatically.


## Oddbean mix targets (measured on the references)
- The bed never stops: near-silent audio (< -50 dB) 0 to 1 % of the runtime. Music or ambience plays from the first to the last frame.
- Use `under_voice_db` 6.5 to 7.5 (the references are steadier and a little louder under the voice than the older 9 to 12). The 90th minus 10th percentile of short-term loudness should be 14 to 21 dB.
- Real low end: 24 to 40 % of the energy between 40 and 200 Hz.
- An effect on EVERY transition: a whoosh or swish on whips, a soft swish or airy rise on dissolves and glides, a thud or impact on cuts and kicks, steps and prop sounds under the action.
- Loudness -14.0 to -14.5 LUFS, true peak at most -1 dBTP.
