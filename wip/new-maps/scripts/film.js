export const meta = {
  name: 'film-makers',
  description: 'Arrival scene, world-page diorama and studio picture for each map that has landed',
  phases: [{ title: 'Film', detail: 'one film-maker per map' }],
}
const SP = '/tmp/claude-0/s/292981544626/scratchpad'
const BRANCH = 'claude/peaceful-davinci-qg5a5h'
const REPORT = {
  type: 'object',
  properties: {
    landed: { type: 'boolean' }, scene: { type: 'string', description: 'the arrival scene, beat by beat, in three sentences' },
    picture: { type: 'string', description: 'what the studio picture shows, in two sentences' }, checks: { type: 'array', items: { type: 'string' } }, open_issues: { type: 'array', items: { type: 'string' } },
  },
  required: ['landed', 'scene', 'picture', 'open_issues'],
}
const results = await pipeline(args.maps, (m) => agent(`You are the film-maker for one new map of a Roblox-style browser shooter (pure Python 3 server + vanilla JS WebGL client, no asset files): "${m.name}" (id \`${m.id}\`) in the server world \`${m.world}\`. The map has just landed; a playtester is working on it at this moment. You make the three things people see before they play it. The owner of the game asks for every new area to have "a transition slide" and to "ENRAPTURE THE MINDS AND HEARTS OF THE PLAYERS": this is that. You work in your own git worktree (your current directory); about 60 agents share this machine. Start with: git rebase -q ${BRANCH}

READ: ${SP}/guide/COMMON.md (numbers, look, slot script, landing), ${SP}/brief/${m.world}/${m.id}.md (the concept; its Arrival paragraph is your starting point), the map's module and its script static/js/worlds/${m.world}/${m.id}.js, static/js/game/area_intro.js (the stage: AreaIntro.register, its kit, cues, shakes, title), and three of the best existing arrival scenes, in static/js/worlds/*/*.js of the newest maps (tomorrow, stepwells, riverboat, highland, honeycomb, riad, shoals...). Look at what they look like: ${SP}/slot.sh python3 tools/shots.py <world> <map> --intros --out ${SP}/work/film_${m.id}

1. THE ARRIVAL SCENE (6-7 seconds, played whenever the server moves here). Replace the builder's placeholder. A small film of its own, on a set made for it, not a slide with a caption: a beginning, a surprise, a title that lands in the map's own lettering; layered drawing with depth, light and particles; movement in every frame; sound cues registered in the script (GameAudio.register, prefixed like the map's others) that fit the beats; a joke or a wonder people will want to see twice. Unlike every existing one. Watch it at 10+ moments (--times "0.3,0.9,1.5,...") and fix what is stiff, empty, unreadable or cut off; it must also hold up at its first and last frame.
2. THE DIORAMA (Thumbs.registerWorld, the small live scene on the world page): the map's landmark and hook, players in classic colours, a camera that flatters it; --thumbs shows it.
3. THE STUDIO PICTURE: follow ${SP}/guide/thumbstudio.md exactly (example: ${SP}/guide/thumbstudio_example.js): tools/thumbstudio/sets/${m.world}/${m.id}.js, one frozen, funny, exciting moment that could be no other map; look at 4-5 existing pictures of this world in static/img/thumbs/${m.world}/ first (convert .webp to .png with python3 and PIL into ${SP}/work/film_${m.id}/ to view them) and stand beside the best of them; expect 8-15 cheap preview rounds; then the final render.

Animals from boxes only; people are faceless mannequins except players and infected; no real brands, films, songs or people. In the map's script touch ONLY what is under the line \`// ==== arrival and picture ====\` (add the line if it is missing); the rest belongs to the playtester. Check at the end: node --check on both files, the world's client test with the map alone (relaytests.py --solo ${m.id} --only catalogue, lltests.py --solo ${m.id} --only catalogue, or eventtests.py ${m.world} --solo ${m.id} --only client), then land with ${SP}/land.sh "${m.name}: its arrival, its diorama and its picture". Land the arrival scene as soon as it is good, the picture after. Never touch the reel sheets, never commit anything under wip/. Your final answer goes to the lead as data: be exact and honest.`, { label: `film:${m.id}`, phase: 'Film', schema: REPORT, isolation: 'worktree' }).then((r) => ({ id: m.id, ...r })))
return results
