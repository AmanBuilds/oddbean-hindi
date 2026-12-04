# Voice, silence and word timestamps (no speech model, no downloads)

ORDER: normalise, find the pauses, remove the silent parts, (gently speed up a slow voice), THEN take the word timestamps from the cleaned audio. Picture, captions and sound are timed to the cleaned file only.

`SK` = the folder that holds this SKILL.md (find it once: `SK=$(dirname $(find / -path '*oddbean/SKILL.md' 2>/dev/null | head -1))`). `SHORT` = `/tmp/oddbean/short-N`. `VOICE` = `SHORT/voice`. The user's audio is at `/mnt/user-data/uploads/`; copy it into VOICE. If the upload is a video (mp4, mov), ffmpeg reads its audio the same way.

Commands (all plain `python3`, nothing to install):
1. Normalise (any format): `python3 $SK/scripts/prep_voice.py VOICE/<file> VOICE/voice_norm.wav` (48 kHz mono, -16 LUFS, peaks limited).
2. First pass, to find the pauses: `python3 $SK/scripts/align_words.py VOICE/voice_norm.wav SHORT/script.md VOICE/words_raw.json`
   The script file holds the approved script in one code block (script.md). The aligner finds speech and pauses in the waveform, gives every script word an expected length from its syllables, matches word groups to speech segments (rewarding pauses after punctuation), and snaps word starts to energy dips and onsets. `warning` or `fit` above 0.45 means the recording differs from the script: tell the user plainly; captions follow the script.
3. Remove silent parts: `python3 $SK/scripts/trim_silence.py VOICE/voice_norm.wav VOICE/words_raw.json VOICE/trimmed.wav VOICE/words_shifted.json`
   - Pauses longer than 0.26 s become 0.28 s; shorter ones stay.
   - Up to four dramatic pauses keep their natural length (at most 1.2 s): after the hook, before the pivot ("you see"), before the twist, before the last line.
   - The voice starts 0.03 s before the first word and ends 0.12 s after the last word.
4. Slow voice: `python3 $SK/scripts/pace_voice.py VOICE/trimmed.wav VOICE/words_shifted.json VOICE/final.wav VOICE/words_paced.json` (only a voice slower than 3.2 words per second is sped up, by at most 1.15x, pitch kept).
5. Final word timestamps from the cleaned audio: `python3 $SK/scripts/align_words.py VOICE/final.wav SHORT/script.md SHORT/words.json --digits` (numbers become digits for the captions: `text` = "50", `spoken` = "fifty").

Measured accuracy on test voices (slow, normal, fast, with background noise): median word-start error about 30 ms, 90 % of words within about 0.15 s. Fine for captions and cuts; do not promise frame-exact lips.

Sanity checks on SHORT/words.json (fix by hand if needed): starts increase, no word shorter than 40 ms unless it is "a" or "I", the first word starts within 0.15 s, the number of words matches the script. If a few words are clearly off, shift them by hand in the JSON.
