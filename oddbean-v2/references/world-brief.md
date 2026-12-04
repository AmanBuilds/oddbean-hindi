# World brief (mandatory, before the flow plan)

Every story gets its OWN world. Do this after the script and the voice timing, and write it at the top of `SHORT/flow.md`.

1. **Setting:** where and when the story really happens (a foundry yard in the 1800s, an alpine railway, a farm, a gas station,
   a race track, a ship at sea). Use the real setting, not a generic room. If the story has two or three places, each gets its
   own look (colour family, light, ground, sky).
2. **Landmark:** one big recognisable thing that shows in the first wide shot (water tower, mountain with tunnel, battleship,
   windmill, stand full of spectators, bridge).
3. **Time and weather:** a light preset per place (gold, night, inside, haze) and a season (snow, autumn colours, summer).
   Do not use the same light for the whole short.
4. **Palette:** pick the colour family and accent from the story (cold blues for snow, orange and brown for a foundry); two
   different shorts must not share a palette.
5. **Prop list:** at least 15 named props that belong to this place (tools, signs with the story's own words, crates, barrels,
   cones, flags, bunting, carts, tracks). Empty floors and bare walls are a bug.
6. **Scale ladder:** plan shots at three scales: wide landscape (a whole mountain, the ocean, a full stand), character scale, and
   macro or cutaway inserts. Plan at least one fast fly-through or follow shot.
7. **Visible progress device:** something that changes on screen as the story escalates: holes in a field, a growing pile, a
   filling crowd, a counter, daylight turning into night, a crack growing. Build it so it is time-driven (visible windows, anim cards).
8. **Hero object demo:** how the hero object is shown working, and its cutaway or macro (glowing cross-section, closeup of the part).
9. **HUD chips:** 3 to 6 chips or a strip that carry the numbers (`S.hud.chip`, `S.hud.strip`), instead of boards.
10. **Crowd or rival:** one crowd or two rival characters if the story allows it.

## Builders (scenery.py, used as `sc.*`)
rails, locomotive, railcar, tunnel_portal, ship, biplane_card, crowd_stand, windmill, barn, silo, plowed_field, hole, cannon,
furnace, gas_station, suspension_bridge, water_tower, snow_world, wheel_card. Combine them with kit.house, kit.tree,
kit.mountains, kit.hills, kit.water, kit.ground, kit.fence, kit.flag, props (crate, barrel, cone, car, bunting).
If the story needs a thing that does not exist (a lighthouse, a mine, a ferris wheel), add a builder to scenery.py first, from
boxes and cards, and test it with stills. Do not substitute a text card.

## Check before building
- Can you tell the story from the first wide frame alone (place, era, mood)? If not, the world is not specific enough.
- Is any room-preset wall or tile floor visible in more than 25 % of the shots? If yes, redesign.
- Does every beat after the hook show something moving or changing? If a beat is only text on a board, replace it.
