# Camera grammar (v2) - measured, then written as rules

Measured on 10 reference shorts of the user (same method on our own 7 shorts, `scripts/measure.py`, 15 fps, global image
motion by tracked features + similarity transform, speed as percent of the frame width per second).

| number (median, range) | 10 reference shorts | our 7 shorts (v1) | v2 target |
|---|---|---|---|
| camera moving more than 10 %/s | 50 % (33 to 82) | 33 % (30 to 47) | 45 % or more |
| camera moving more than 2 %/s | 89 % (48 to 98) | 52 % (47 to 67) | 80 % or more |
| completely still frames (under 1 %/s) | 7.5 % (1 to 31) | 36 % (22 to 41) | 15 % or less |
| moves per 10 s (bursts of motion) | 10.5 (7.6 to 13) | 5.3 (4.3 to 11.9) | 8 or more |
| median length of a move | 0.2 to 0.5 s | 0.1 to 0.8 s | 0.3 to 1.3 s |
| hard cuts per video | 0 to 36 (three of ten have almost none) | 2 to 15 | 0 to 6, plus dissolves |
| what moves | push-in about 40 %, pull-back about 25 %, side about 25 %, tilt about 10 % | similar mix | keep the mix |

The reference camera never stops: above 2 %/s about nine frames in ten. Ours rested after every glide (35 % still frames).
That is the largest measurable difference and the most likely reason viewers leave in the middle.

## Rules
1. **Write takes, not shots.** One take = one continuous camera that visits several subjects (`director.take()`). Cut or dissolve
   only when place or time changes. Average take 3.4 to 5 s, but never lock the camera.
2. **A stop about every 2 s** (8 to 13 moves per 10 s); the move takes most of the gap, so the camera is travelling most of the time.
3. **Land on words.** Every move ends on the word it is about (`anchor(S, "gorilla")`): the noun arrives with the push-in.
4. **Mostly push-in.** Push-in 45 %, pull-back 25 %, sideways or arc 20 %, tilt 10 %. Pull back to reveal, push in to feel.
5. **Ease with the peak at 40 %** of the move (`ease="peak40"`): soft start, speed peaks at 40 %, longer settle. The engine default
   for `take()`.
6. **Never completely still.** The v2 camera has a built-in slow sway (`breath`) so even a hold keeps moving. Do not turn it off.
   Add your own move every 2 to 3 s (move bursts: 8 to 13 per 10 s).
7. **Shot size as a verb:** ECU, CU, MCU, MS, FS, WS, EWS (`SIZE_DIST` in director.py). Alternate wide and close; a long take should
   cross at least two sizes.
8. **Arc** (`stop(arc=25)`) when moving between two subjects of equal weight; push straight at the subject that carries the word.
9. **Whip** only for a place change; hard cut only for a reveal or a joke beat.
10. **Check:** `render.py check` prints `takes check` (take length, travel share) and the gates (`head is cut by the frame`, `face
   under the caption band`, `camera only N m from a head`). Gates must be 0 before the full render. After rendering, run
   `measure.py` and compare with the target column; run `sheet.py` and look at every sheet.

## Test of the v2 camera (same 17.5 s of the Brooklyn Bridge short, same world, 720p, `measure.py`)
| camera | moving > 10 %/s | moving > 2 %/s | still frames |
|---|---|---|---|
| v1 (shots, rests after each glide) | 44 % | 53 % | 42 % |
| v2 breath sway only | 45 % | 71 % | 16 % |
| v2 take() that lands on words + breath | 54 % | 73 % | 10 % |
Reference median: 50 % / 89 % / 7.5 %. Moves per 10 s in the take test were 6.3 (reference 10.5): add a stop about every 2 s.
Only 17.5 s were tested; the effect on viewers is not measured.
