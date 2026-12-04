# Look targets (oddbean)

Numbers measured on the seven reference shorts (see style-bible.md). Judge every still against these and against `assets/reference-sheets/`.

## Frame
9:16, 30 fps, 720x1280 by default (the user's choice; 1080x1920 only when the user asks). Length follows the voice.

## Colour and light (measured)
- Mean HSV saturation 44 to 64 %; mean value 48 to 73 %; mean RGB luma 88 to 142; dark pixels (<40) 7 to 25 %; bright (>215) 4 to 18 %.
- FFmpeg `signalstats` on the final mp4: the engine's checks allow YAVG 100 to 135 and SATAVG 22 to 50 (advisory in oddbean, aim for the middle).
- One dominant hue per scene plus one accent, cool against warm, 5 to 14 palette changes per minute. Night = blue-violet with warm practical lights. Characters take the scene colour.
- No pure black areas (captions excepted). Bloom on lamps, windows, neon and glowing props; haze with distance; soft depth blur (15 to 67 % of frames soft or fast).

## Characters
Cream or white egg-shaped head wider than tall, tiny dot eyes with thick expressive brows, thin stick limbs, ball hands, costume that names the role, thick dark outline. 3 to 6 per short. Identity comes from clothes and one or two features. Rage = a coloured head with steam.

## Props and sets
Hero props are richer than characters (labels with small print, glass, metal, liquid, wear). Sets are dense and connected (world-building.md). Signs carry readable real text.

## Effects
At least one signature effect from the story (steam, smoke, dust, snow, splash, sparkle, flames, light shafts, ring). Add weather and atmosphere when the place needs it. Exaggeration is allowed and funny.

## Kept from the engine
No shimmer (flat painted textures with drawn detail, mipmapped), supersampled outlines, background blur that keeps in-focus lines sharp, whip smear. The renderer is a 2.5D cartoon engine: real perspective floors, walls and boxes, camera-facing inked cards for characters, animals and small props.
