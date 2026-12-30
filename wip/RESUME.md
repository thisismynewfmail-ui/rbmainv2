# Mobile worlds: where they stand (paused 30 Dec 2026, 02:00 UTC)

Temporary notes, to be deleted with wip/pocket_scratch.tar.xz before merging.

State is as on 27 December: engine, props, sound and physics finished; server half built, its review not finished; all thirteen design documents written (make_way's still to be checked against its prototype); twelve worlds begun, none playable; the site's own pages for phones not started.

## First on resuming: make the shared engine lag-free, before any world is built on it

tools/pocket/lag.js is new. It plays a world with the processor slowed to a quarter and reports, map by map: time to build, time per frame, hitches, memory thrown away, draw calls, triangles, late graphics work; --worst names the functions, --live measures the real clock. The small example world today: 8.8 MB of memory thrown away a second (limit 0.9), the HUD forcing 38 page layouts a second, hair 3,416 triangles a head whatever its size on screen.

To do, in static/js/pocket only (engine files shared with the desktop stay as they are):
1. No throwaway memory in the frame: matrices written straight into the buffers (core.js xf with an out argument, Puppet.solve and draw, Group.xform kept between frames when nothing moved, FX weather and bricks).
2. Pets and animals: rebuild their parts less often, or stamp recorded poses, instead of building every part every frame.
3. HUD: restart animations without forcing a layout (ui.js replay), contain each layer, reuse the flying numbers.
4. Low-polygon twins of heavy meshes, made automatically, used when small on screen and always in the shadow pass.
5. Shaders: a solid variant without discard, medium precision where it does no harm, sky noise from a small texture. Solid things drawn front to back, ground last.
6. Even frame pacing: snap the step to the screen's own rhythm, allow one step up to about 21 ms, half rate on 120 Hz screens that cannot keep up.
7. Quality: try the phone out behind the first curtain, then change resolution quickly and in small steps before giving up shadows; step back up between runs; lighter sound on weak phones.
8. Everything compiled, uploaded and painted behind the curtain, nothing in mid-play.

Then: finish the server review (with the two small additions, and the scripts sent to phones as one compressed file), restart the world builders with lag.js limits as part of "done", and carry on as planned.
