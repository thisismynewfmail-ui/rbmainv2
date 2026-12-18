# Blockhaven key art: "Pet Day in Haven Square"

![Six friends and their pets celebrating Pet Day in Haven Square](blockhaven_friends_and_pets_1920x1080.png)

**`blockhaven_friends_and_pets_1920x1080.png`** is the finished 1920×1080 image.
It is Pet Day in Blockhaven's town square. A balloon arch reads "PET DAY!",
there is bunting from lamp post to lamp post, the Ferris wheel and the clock
tower rise over the rooftops, and the whole town is out with their pets. Six
friends and their pets are caught at the peak of the moment as the camera
finds them. Every one of them turns to look straight down the lens.

Everything in it is the game's own. The characters are built by
`Avatar.build()` and `Pet.build()` from `static/js/engine`. They wear real
catalogue items from `app/models/catalog.py`, in their original colours, and
the two things they hold are real catalogue items too. The square uses the
haven's own props from `static/js/family/haven.js`, such as the fountain,
lamp posts, benches, lemonade stand, boombox, houses and apartment blocks,
plus the game's studded plastic, meshes and texture painters.

## The cast

Every player has the same skin, `#ffdd45`, and so do the bare legs under
shorts. Each look is built around one colour family, so no two friends blend
together. Each also has its own silhouette (wings, a top hat, a mohawk of
light, balloons), so everyone reads at a glance.

| Player | Look (real catalogue items) | Pet (real pet wardrobe) | The moment |
| --- | --- | --- | --- |
| **Lily** | Rainbow Blush, Sunday Best Bob, Glitter Tiara, Rainbow Jumper, Zig-Zag Dungarees, Pastel Butterfly Wings | **Mochi**: Fairy Wings, Fluffy Ruff, Cheek Stickers | Up on the bench in the middle with her arms flung up, while Mochi rides on her head, cheering with heart eyes |
| **Leo** | Egg-cited, Strongman's Handlebar, Ringmaster's Topper, Ringmaster's Tailcoat, Court Breeches, Champion's Belt, Hero Cape; holding the **Confetti Cannon** | **Ember**: Hero Cape, Sporty Jersey, Brave Plaster | Leaping with his popper going off over everyone's heads, slapping a mid-air high five with Ember |
| **Nova** | Pixel Smile, Laser Mohawk, Synth Jacket, Glow Leggings, Neon Belt, Neon Wings; holding the **Glow Stick Bundle** | **Pixel**: Mini Jetpack, Star Shades | Spinning on one foot with rings of light around her, while Pixel loops through them on her jet boots |
| **Ivy** | Lucky Wink, Aurora Ombre, Starlight Wreath, Silver Sequin Jacket, Starlit Slacks, Wings of Ice | **Luna**: Tiny Witch Hat, Starry Robe, Moon Pin | Kneeling on the paving with Luna squeezed cheek to cheek, winking at the lens |
| **Kai** | Starry-Eyed, Messy Quiff, Runaway Balloons, Hawaiian Shirt, Grass-Stained Jorts | **Fern**: Froggy Beanie, Denim Overalls, Cosy Scarf | Running in late, with Fern pulling him into the photo by the hand |
| **Max** | Shades, Midnight Slick, Cassette Headphones, Expedition Parka, Blast-Proof Trousers, Keytar | **Oreo**, a Mochi in her owner's black and white: Dapper Bow Tie, Monocle, Little Crown | Lounging along the front like a cover model while Oreo sits up on his hip and waves |

The pets keep their species' own skin tones. Hearts rise over the happiest
ones, music comes out of Max's boombox, and confetti hangs in the air and
lies scattered on the paving.

## The square

The square is built the way a film set is: only what the camera sees, but
all of it.

* **The far side** is a terrace of shopfronts facing the lens: Bakery, Pet
  Zone, Hat Shop, Flowers, Books, Toy Shop, Greengrocer, Arcade and Gifts.
  Each has striped awnings, a sign, display windows, framed windows with
  flower boxes and its own roof.
* **The café and the ice-cream parlour** are angled in at the sides. The
  café has a terrace of tables under parasols, and the parlour has a giant
  cone on its roof.
* **In between** are the fountain and its brick ring, the lemonade stand,
  balloon and treats stalls, a dance floor with speakers, benches, planters,
  trees and lamp posts. Every lamp post has a bunch of balloons and bunting.
* **Beyond** are the Ferris wheel, the clock tower, apartment blocks,
  houses, hills, the lighthouse, far mountains, hot-air balloons and the
  haven itself floating in the sky.

About two dozen townspeople are out of focus behind the friends, all in real
catalogue items and the same `#ffdd45` skin. They dance, queue for treats,
sit on the fountain's rim, walk their pets, buy lemonade, sit at the café,
wave from a balcony and take a photo of the photo.

The background is kept deliberately darker and quieter than the cast, so
nobody fades into it:
* the square is built in deep jewel tones on dark slate paving, with no white
  balloons, bunting or clouds to pull the eye
* the decorations come in a few coordinated hues rather than a rainbow
* the renderer lights the world at 72% while the cast stays fully lit
  (`worldLight`)
* the world keeps 40% of its colour, faded in with distance so the far
  square is the quietest (`worldSaturation`, `worldSaturationRange`); the
  sky is softened too
* a kicker light from behind rims every character
* a shallow depth of field keeps the cast crisp and the town soft
* a sky fill that is kept mostly white, so yellow skin stays warm in shade
  instead of turning olive

## Rendering it again

```bash
node image_out_mat/render.js             # the final image (about 3 minutes on a CPU)
```

```bash
node image_out_mat/render.js --preview   # a quick look in about 30 seconds
```

```bash
node image_out_mat/render.js --preview --debug lookbook --out /tmp/lineup.png   # every look and pet in a row
```

The other debug views are `--debug top`, `left`, `right`, `close`, `wide`, and
`nodof`, which is the shot itself without depth of field. A render also prints
where each face lands in the frame and flags any face that something else
covers.

It needs Node, Playwright's Chromium and Python 3. It needs no GPU and no
running server: `export_items.py` writes the catalogue items the scene uses
into `items.js`, and `scene.html` loads the engine straight from
`../static/js/engine/` over `file://`.

## The files

| File | What it is |
| --- | --- |
| `scene.js` | The scene: the shot, the six looks, the choreography, the pets, the set, the townspeople, the confetti and light trails, and the lights. It adds posing on top of the game's rig: a head that turns to find the camera and stays upright whatever the body is doing, a chest that bends at the waist, a body that leans, tips over and leaves the ground, arms aimed at points in the world, catalogue items held in any hand at any angle, and pets placed by their own bones (on a head, in a hug, hand in hand). |
| `studio.js` | An offline renderer for still images. It draws exactly what the game draws: the same part lists, the meshes from `Geometry.build()`, and the engine's texture atlas repainted at 4× resolution so faces stay sharp. It then lights them for a still image:<ul><li>soft sun shadows from many jittered shadow maps</li><li>sky light with real occlusion from 150 directions</li><li>a rim light</li><li>depth of field, with the characters' see-through parts (fairy wings, neon fins, glass balloons) laid on afterwards so they stay as sharp as their wearers</li><li>bloom</li><li>a hue-preserving tone curve that keeps the yellow yellow</li><li>a 2× supersampled downsample</li></ul> |
| `scene.html` | Loads the engine, the items, the renderer and the scene. |
| `render.js` | The Playwright driver that renders the scene in headless Chromium (software WebGL2) and writes the PNG. |
| `export_items.py` | Exports the catalogue items (wearables, pet items and held items) that `scene.js` names into `items.js`. |
| `items.js` | The exported items. It is generated by `export_items.py`, so don't edit it by hand. |
