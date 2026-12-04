# Oddbean style bible (measured on the seven reference shorts)

Read this first. Every number below was measured with ffmpeg, numpy and OpenCV on the seven reference shorts, or read by eye from
frames (marked "est."). The contact sheets are in `assets/reference-sheets/` (look at them before you plan a short).
The references are another channel's finished videos. We copy their STYLE and CRAFT only. Never reuse their stories, scripts,
characters, signs or titles (see the list at the end).

## 1. What the channel makes
Short explainers (45 to 65 s) about a strange real-world rule, trick, practice or phenomenon and the hidden logic behind it.
Titles: "The Window That Breaks Japan's Gambling Law" (legal loophole), "This Shape Saved Roller Coasters" (engineering),
"Why Sailors Carried Storm Oil" (physics and sea lore), "The Instinct That Makes You Crash" (psychology), "What the Grave Bell
Really Meant" (history and myth), "Why Perfect Railroads Don't Work" (infrastructure and economics), "The Burglar Who Only Moved
Furniture" (odd crime). Pattern: a bizarre result first, the reason later, told as a mini story with 3 to 6 stick-figure characters.

## 2. Frame
9:16, 30 fps, H.264 + AAC. References: 1080x1920 (six of seven), bitrate 2.8 to 4.3 Mbps. Oddbean renders 720x1280 by default
(the user's choice); keep bitrate high (the renderer's CRF is already tuned, do not lower it).

## 3. Editing: the picture is continuous
Total scene changes (hard cuts + dissolves + glides + whips) are 1.6 to 4.0 per 10 s, mean 3.1. That is the same count the old
shorts had, but the references make almost all of them SOFT.

| ref | length | hard cuts | soft changes | total per 10 s | mode |
|---|---|---|---|---|---|
| 1 roller coaster | 63 s | 1 | 17 | 2.8 | one take |
| 2 railroads | 65 s | 2 | 23 | 3.8 | one take |
| 3 grave bell | 59 s | 0 | 19 | 3.2 | one take |
| 4 Japan window | 45 s | 1 | 6 | 1.6 | one take |
| 5 burglar | 58 s | 0 | 18 | 3.1 | one take |
| 6 crash instinct | 59 s | 13 | 7 | 3.4 | hybrid |
| 7 storm oil | 65 s | 8 | 18 | 4.0 | hybrid |

- One take (refs 1 to 5): zero or one hard cut in the whole video. The camera never stops, and places change by a ghost
  dissolve of about 0.3 s (the old picture shows as a see-through layer while the new one is already moving), by a camera
  move through the set, or by a whip. See `assets/reference-sheets/transitions_dissolve_close_up.jpg`.
- Hybrid (refs 6 and 7): the first 23 to 26 s are one continuous take, then the edit speeds up (median shot 2.8 to 3.3 s,
  shortest 0.8 s) for the action part. Use this mode for stories with a chase, crash or fight.
- Our old shorts: 20 to 26 hard cuts and 0 soft changes in 80 s. That is the single biggest difference.

## 4. Camera and motion
- Mean frame-to-frame change (72x128 grey, 30 fps): references 4 to 10, old oddbean-less shorts 0.7 to 1.1.
- Frame classes (share of frames): static (<2) 10 to 36 %, moving 41 to 58 %, fast (>8) 14 to 43 %. The camera is almost never still.
- Moves seen: crane down from a high wide into the scene, long glide through a set, orbit around a hero, dolly along a rail or
  road, push-in on a face for a reaction, dutch tilt in storms, first-person views (inside a car with steering wheel and
  dashboard, through a telescope/peephole circle, over a ship's rail), top-down "dollhouse" view of a room with the roof cut away,
  2D underground cross-section (a coffin below a grave bell) used as a diagram inside the 3D world.
- Camera shakes on impacts, crashes and heavy beats. Slow constant push on dialogue and reaction shots.
- Characters and props are always slightly alive (breathing, blink, cloth, dust, snow, steam, drips).

## 5. World
- Real sets, not backdrops: a pachinko hall with a vanishing-point row of machines, a prize counter with shelves of products, a
  neon alley, a roller-coaster park with loops, banners and a ferris wheel, a desert railway with telegraph poles and a station hall, a
  snowy village with lit porches, an attic bedroom with a patchwork quilt, a yellow 1950s kitchen with a checkered floor, a prairie highway with a giant tree and
  a neon sign, a pirate ship deck with ropes and sails, a stormy sea.
- Vehicles and machines are built from parts with correct proportions (police SUV with light bar, sedan, tow truck, ship, train, coaster car).
- Signs carry real readable text (even Japanese), notices carry small print and amounts.
- Weather and atmosphere: snow, rain, fog, dust, lightning, moon and clouds, sun shafts, lens bloom, lamps and neon glowing.
- Exaggeration is part of the humour (a mushroom cloud for a crash, a tornado, a giant tree).

## 6. Light and colour
- One dominant hue per scene plus one accent; cool against warm. Palette changes 5 to 14 per 60 s (mean 10).
- Night scenes are blue-violet with warm practical lights (windows, lanterns, neon); interiors warm; days saturated blue sky + green or orange land.
- Characters take the scene light (a purple-lit face in a neon alley, a warm glow by a lantern).
- Mean HSV saturation 44 to 64 % (one ref 28 %), mean value 48 to 73 %, mean luma (RGB) 88 to 142, dark pixels (<40) 7 to 25 %, bright (>215) 4 to 18 %.
- Soft depth blur on backgrounds, glow on lights, haze with distance.

## 7. Characters (est.)
Big white or cream egg head (wider than tall), tiny dot eyes with thick expressive brows, long thin stick limbs, ball hands, costume
that names the role (police cap with star, chef hat, bowler, striped train cap, pirate hat, sheriff hat, nightcap). Thick dark outline,
slightly thicker in close-ups. Rage = purple head with steam. 3 to 6 characters per short, each with one or two identity features.

## 8. Captions
1 to 2 words at a time, white bold rounded font with a black outline, no box. Caption centre 70 % from the top (engine: 70.6 %), width 30 to 73 % of
the frame for normal words. In the clean ones the caption changes 2.5 to 2.7 times per second (about 150 spoken words a minute).

## 9. Audio
- Loudness -14.0 to -14.3 LUFS integrated, LRA 1.7 to 3.2 LU, true peak -0.2 to -2.2 dBFS.
- A bed of music/ambience never stops: near-silent frames (< -50 dB) are 0 to 1 % of the audio.
- The 90th minus the 10th percentile of short-term loudness is 14 to 21 dB (our old shorts: 21 to 25 dB). So the bed sits a bit higher and steadier: use `under_voice_db` about 6.5 to 7.5, not 9 to 12.
- Bass (40 to 200 Hz) carries 24 to 40 % of the energy: the music has real low end.
- Sound effects on every transition, impact and prop action.

## 10. Story formula (unchanged, see script.md)
Hook with the strange result, escalation, "Wait, what?" beat, pivot with "You see" at 70 to 85 %, execution, twist ending. 112 to 295 words.

## 11. What the first oddbean-less shorts got wrong
| thing | reference | old shorts |
|---|---|---|
| scene changes | soft (dissolve, glide, whip) | hard cuts |
| motion | 4 to 10 | 0.7 to 1.1 |
| inserts | 3D props and sets; diagrams only for cutaways | flat cards on empty floors |
| camera | always travelling | locked on cards |
| bed | continuous, 6 to 7 dB under voice | 9 to 12 dB under, wide swings |
| world | connected, dense, lit | one small stage per scene |
| frame | 1080p, 3 to 4 Mbps | 720p, 1 to 2 Mbps |

## 12. Stories already taken (never retell them)
Pachinko prize window; roller-coaster loop shape; storm oil; target fixation and a tree; grave bell; competing railroads; a burglar
who moves furniture. Also never retell the earlier made shorts (molasses flood, Lake Nyos, Wow! signal, Emu War, pigeon superstition, Pando, and in later chats: the invisible gorilla study, the Millennium Bridge wobble, the Hanoi rat tails).
