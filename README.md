# Oddbean Hindi — hybrid workflow

## Har video ke liye
1. **Chat mein (Claude):** topic -> Hindi script -> objects -> `story.py` -> stills se check. Claude aapko `shorts/<naam>/` folder (zip) deta hai.
2. **Aap:** us folder ko repo ke `shorts/` mein upload karo.
3. **Actions:** Actions -> **oddbean-render** -> Run workflow -> folder ka naam. ~15-25 min baad video + title/tags Telegram par.

## Ek baar ka setup
- Is folder ko GitHub repo mein daalo (public). Secrets: `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID` (pehle wale hi).
- Chat mein claude.ai ka Code execution + file creation on hona chahiye (story.py ke stills ke liye).

## Files
- `oddbean-v2/` — aapki skill (engine). Sirf 2 badlav: Devanagari caption font, aur Hindi shabdon par `S.at("शब्द")`.
- `tts_hi.py` — free Hindi awaaz (edge-tts), har vakya alag; shabd-time Edge se, na mile to anumaan. `--estimate` = bina network ke anumaan (chat mein planning ke liye).
- `build_sound.py` — `audio/sound_spec.json` mein samay shabd se likhte hain (`{"at":"रेत"}`), voice ke baad apne aap numbers ban jate hain.
- `shorts/_template/` — folder ka dhancha.

## Dhyan rakhne wali baatein
- Workflow abhi **sirf template story par local test hua** (Hindi caption, sound, 3-sec clip). Pehli asli GitHub run mein chhote fix lag sakte hain.
- Shabd-timing ka anumaan 0.1-0.2 s galat ho sakta hai; captions aur camera "landing" thoda aage-peeche ho sakte hain.
- Duniya ke andar likhe signs English rehte hain (reference jaisa); sirf captions aur awaaz Hindi hain.
- Skill ki apni limit: ye 2.5D cartoon engine reference videos se detail, motion aur sharpness mein kam rehta hai.
