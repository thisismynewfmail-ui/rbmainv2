export const meta = {
  name: 'studio-pictures',
  description: 'A studio picture (key art) for each map that has landed',
  phases: [{ title: 'Picture', detail: 'one artist per map' }],
}
const SP = '/tmp/claude-0/s/292981544626/scratchpad'
const BRANCH = 'claude/peaceful-davinci-qg5a5h'
const REPORT = {
  type: 'object',
  properties: {
    landed: { type: 'boolean' }, picture: { type: 'string', description: 'what the picture shows, in two sentences' },
    rounds: { type: 'number' }, open_issues: { type: 'array', items: { type: 'string' } },
  },
  required: ['landed', 'picture', 'open_issues'],
}
const results = await pipeline(args.maps, (m) => agent(`You are the key-art artist for one map of a Roblox-style browser shooter: "${m.name}" (id \`${m.id}\`) in the server world \`${m.world}\`. Its picture goes on the website's world page and spins past in the reel when somebody joins: it must make a person press Play. You work in your own git worktree (your current directory); about 60 agents share this machine. Start with: git rebase -q ${BRANCH}

READ: ${SP}/guide/thumbstudio.md (the whole way it is done, the helpers, the commands -- follow it exactly), ${SP}/guide/thumbstudio_example.js and look at ${SP}/guide/thumbstudio_example.png; ${SP}/brief/${m.world}/${m.id}.md (the map's concept); the map's own module and its script static/js/worlds/${m.world}/${m.id}.js (its diorama, its rigs); and render its own views (${SP}/slot.sh python3 tools/shots.py ${m.world} ${m.id} --out ${SP}/work/pic_${m.id} --rigsettle 0.5) to see its real colours and landmarks. Look at 4-5 of the existing pictures of the same world in static/img/thumbs/${m.world}/ (convert the .webp to .png with python3 and PIL into ${SP}/work/pic_${m.id}/ to view them).

THEN write tools/thumbstudio/sets/${m.world}/${m.id}.js: one frozen, funny, exciting moment that shows this map's hook and could be no other map: a strong silhouette of its great landmark, characters big and clear in the foreground in action poses with real items, the mode's object where it fits (flag, cart, chest, props, knife and clue...), saturated colours, depth, a clear light. Preview, LOOK at it with the Read tool, criticise it like an art director (composition, readability at 230 pixels wide, empty corners, clipped bodies, things that do not read, colours like mud), fix, repeat until it stands beside the best existing pictures of the world: expect 8-15 rounds. Animals from boxes only. No text beyond a sign or two. Then the final render, look again, and land with ${SP}/land.sh "${m.name}: its picture" -- only the set file and static/img/thumbs/${m.world}/${m.id}.webp. Never touch the reel sheets, never edit the map's own files (somebody else is testing them).`, { label: `picture:${m.id}`, phase: 'Picture', schema: REPORT, isolation: 'worktree' }).then((r) => ({ id: m.id, ...r })))
return results
