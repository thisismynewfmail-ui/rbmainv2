export const meta = {
  name: 'build-world-maps',
  description: 'One team per server world: build 8 new maps, playtest and fix each, then art-direct each',
  phases: [
    { title: 'Build', detail: 'one builder per map, all at once' },
    { title: 'Playtest', detail: 'a fresh pair of eyes walks, fights and fixes each map' },
    { title: 'Art', detail: 'an art director lifts the look and life of each map' },
  ],
}

const SP = '/tmp/claude-0/s/292981544626/scratchpad'
const BRANCH = 'claude/peaceful-davinci-qg5a5h'
const W = args.world
const NAME = args.name
const SHOTS = args.shots || W
const GUIDES = args.guides || [W]

const REPORT = {
  type: 'object',
  properties: {
    landed: { type: 'boolean', description: 'true only if land.sh reported that your last work landed' },
    commit: { type: 'string' },
    parts: { type: 'number' },
    summary: { type: 'string', description: 'what the map is now, in 5-10 sentences: places, routes, underground, twist, weather' },
    moving: { type: 'array', items: { type: 'string' } },
    eggs: { type: 'array', items: { type: 'string' } },
    checks: { type: 'array', items: { type: 'object', properties: { command: { type: 'string' }, ok: { type: 'boolean' }, result: { type: 'string' } }, required: ['command', 'ok', 'result'] } },
    fixed: { type: 'array', items: { type: 'string' }, description: 'problems found and fixed (playtest and art stages)' },
    open_issues: { type: 'array', items: { type: 'string' }, description: 'anything not perfect, not verified or left for the next person; empty if none' },
    shared_changes: { type: 'array', items: { type: 'string' }, description: 'any shared file touched and why' },
  },
  required: ['landed', 'summary', 'checks', 'open_issues'],
}

const intro = (m) => `The game is a Roblox-style browser shooter (pure Python 3 stdlib server + vanilla JS WebGL client, no build step, no asset files). The map is "${m.name}" (id \`${m.id}\`) for the server world ${NAME} (\`${W}\`). About 35 agents work on this machine at the same time, each in a git worktree of its own: you are in yours now (your current directory). Start with: git rebase -q ${BRANCH}   (to have everything that landed meanwhile).

READ, in this order:
1. ${SP}/guide/COMMON.md (how everybody works here: numbers, look, commands, landing -- follow it exactly)
2. ${GUIDES.map((g) => `${SP}/guide/${g}.md`).join(' and ')} (this world: what a map must have, the plug-in points, the checks)
3. ${SP}/brief/${W}/${m.id}.md (the concept of this map)
4. app/models/areas/__init__.py, and the exemplar maps the guide names.
If a guide file does not exist yet, somebody is just writing it: read the exemplars meanwhile and look again every few minutes.`

const build = (m) => `You are the designer and builder of one new map, from the first sketch to a finished, tested, landed place. The owner of the game wants maps that take people's breath away: be bold, inventive and thorough, and get every detail of the geometry right.

${intro(m)}

${(args.begun || []).includes(m.id) ? `THIS MAP WAS BEGUN by another builder who was paused in the middle. Do not start again. Pick it up: cp -r wip/new-maps/files/${W}-${m.id}/. . (its unfinished files, all in place: most of the map is there), then git apply --3way wip/new-maps/patches/${W}-${m.id}.patch if there is one (its emblem), read wip/new-maps/notes/${W}-${m.id}.md (what the builder said and did last) and whatever is in ${SP}/work/${m.id}/ (their design and any pieces not put together yet), run and look at what is there, then finish it.` : `Another builder had read their way in but written nothing when they were paused; their words are in wip/new-maps/notes/${W}-${m.id}.md and any design in ${SP}/work/${m.id}/: use them.`}
Never commit anything under wip/.

YOUR JOB: design and build the whole map: its data module, the place itself, ${args.rules ? 'its rules module (the twist / obstacles, server side, with the bots knowing how to play it), ' : ''}its client script (moving scenery, sounds, decal painters${args.rules ? ", the twist's client half" : ''})${args.badges ? ' and its one or two badges (ladder in the data module, emblem in its marked slot in static/js/engine/world_emblems.js)' : ''}. A FILM-MAKER comes in as soon as your map has landed and makes its arrival scene, its world-page diorama and its studio picture, while a playtester tries the map: write only short, plain placeholders for the arrival scene and the diorama (so that the checks pass), at the very END of the script under a line \`  // ==== arrival and picture ====\`, and put all your effort into the place, its life and its play. Work through the passes COMMON.md describes, looking at rendered pictures with your own eyes after each pass, especially from a player's eye height along every route and inside every room and underground. Compare honestly with the best existing map of this world (render one of its views) and do not stop until yours is clearly better. All checks of the guide must be clean. Land a first complete version as soon as it is playable and clean, then keep improving and land again.

Other builders are making these sister maps right now, so stay clear of their ideas: ${args.maps.filter((x) => x.id !== m.id).map((x) => x.name).join('; ')}.

Your final answer goes to the lead as data: be exact and honest (say what you did not verify).`

const playtest = (m, r) => `You are an independent playtester and level designer with the hands to fix what you find. You did not build this map; do not take the builder's word for anything.

${intro(m)}

The builder's own report (claims to check, not facts): ${JSON.stringify(r).slice(0, 6000)}

YOUR JOB: make sure the map is CORRECT and FUN, and fix everything that is not, yourself, in the map's own files:
- Geometry and collision: run mapcheck and the world's solo test; then look for what they cannot see. Render at least 30 views from eye height (feet + 5) along every lane, stair, bridge, tunnel, room, spawn and objective, both ways, plus views from above; look at each one. Hunt: holes and cracks, floating or sunk things, props through walls, walls you can see through, stairs that do not meet their floor, doors that are blocked or lead nowhere, rails missing over drops, invisible or missing collision (compare the drawn look of rotated pieces with what collides), low ceilings (anything under 8, tunnels under 10), dark undergrounds, coplanar flicker, mirrored or clipped lettering, moving scenery sweeping through places where people stand, rigs that throw errors, the world's edge showing.
- Play: walk the routes with the tools' simulated body where they allow it; read the bots' play report in detail and, where the numbers look weak (nobody reaches an objective, somebody stuck, a whole route or floor unused), write a small throwaway script around the test helpers to find where they get stuck and fix the map or its bot data. Check spawns are safe and fair, cover and sightlines sensible, no place that breaks the mode (a spot nobody can be reached in, an objective reachable through a wall)${args.rules ? "; the twist comes round, is announced, is readable, is fair, has counterplay, bots react to it, and it ends cleanly; what the client draws of it matches what the server does" : ''}.
- No flat empty spaces: where a stretch of more than ~30 units has nothing going on, give it terrain, cover and character in the map's theme.
Fix, re-render, re-check, and land (little and often). A film-maker is working on this map at the same time: everything under the line \`// ==== arrival and picture ====\` in the script, and tools/thumbstudio/, is theirs; leave it alone. The next person after you looks after beauty; you look after truth and fun.

Your final answer goes to the lead as data: list what you found and fixed, and what is still open; be exact and honest.`

const art = (m, r) => `You are the art director of this map: the last person to touch it before players see it. It has been built and playtested; your job is to lift it from good to unforgettable without breaking what works.

${intro(m)}

The playtester's report: ${JSON.stringify(r).slice(0, 5000)}

YOUR JOB, in the map's own files:
- Look at it like a player arriving: render its cameras and 20+ eye-height views, next to the best existing map of this world and 3-4 of the pictures in reference_images_to_start_with/game_world_examples/. Write yourself an honest list of the 15 weakest things (dull stretches, empty walls, repeated blocks, colours that fight or go grey, unreadable signs, stiff or missing motion, wrong scale, flat light, theme slips, animals that are not made of boxes, places where the texture does not suit the thing) and fix them, biggest first: composition and silhouettes, colour, painted decals and patterns with real content, depth on facades, furniture and stories in the rooms, planting, light, more and better moving things (at least 15 kinds in all, some of them big), one wonder people will talk about, Easter eggs that reward looking.
- A film-maker has made (or is just finishing) the arrival scene, the world-page diorama and the studio picture: everything under the line \`// ==== arrival and picture ====\` in the script, and tools/thumbstudio/, is theirs. Do not redo them; if the map's colours or landmark change under your hands so much that they no longer match, say so in open_issues.
- Keep it fast (do not double the part count; watch the tick and draw numbers the tools print) and correct: run mapcheck and the solo test again at the end; everything clean; land.

Your final answer goes to the lead as data: what you changed, and anything still short of perfect; be exact and honest.`

const results = await pipeline(
  args.maps,
  (m) => (args.landed || []).includes(m.id) ? { landed: true, summary: 'Built and landed before a pause; its builder may have left small unlanded improvements in wip/new-maps/patches/' + W + '-' + m.id + '.patch (git apply --3way), and its words in wip/new-maps/notes/.', checks: [], open_issues: [] } : agent(build(m), { label: `build:${m.id}`, phase: 'Build', schema: REPORT, isolation: 'worktree' }),
  (r, m) => agent(playtest(m, r || { note: 'the builder died before reporting: check what landed (git log), finish the map first, then test it' }), { label: `playtest:${m.id}`, phase: 'Playtest', schema: REPORT, isolation: 'worktree' }),
  (r, m) => agent(art(m, r || { note: 'the playtester died before reporting: check the map yourself first' }), { label: `art:${m.id}`, phase: 'Art', schema: REPORT, isolation: 'worktree' }).then((a) => ({ id: m.id, playtest: r, art: a })),
)
return { world: W, results }