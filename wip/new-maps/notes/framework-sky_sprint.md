# framework-sky_sprint: what its agent said as it worked (116 steps)

I'll start by reading the pieces I need, in parallel.

My worktree was cut from the merge commit, but the registry files are missing, so they must be on the shared branch. Let me check that.

The shared branch is three commits ahead of my worktree and contains my HEAD, so I can fast-forward onto it cleanly. That's the same thing `land.sh` does.

Now the course kit, the three best-example courses, and the client.

Output is capped at about 30KB, so I'll read these in smaller slices.

Now the client in slices.

Now the movement layer: the engine's movement check, the bots' stepping, the client's step, and the physics on both sides.

I now have the core picture. A few more checks: the bots' level-of-detail stepping, unknown-sound behaviour, where scripts are listed, the in-game screenshot tool, and the thumbnail sets.

Baseline matters here: `--solo honeycomb` already has one failing row before I touch anything. I'll check whether that is flaky or consistent, so I don't later mistake it for my own regression.

I've got the whole picture now. One last check on import weight and circularity before writing, since the course kit will import the framework.

The shared branch keeps moving and nothing conflicts so far. I have enough to write the framework now, starting with the Python side: base class, course machinery, shared pilot and prover.

Now the stock machines, all thirteen of them.

Tightening a few things I noticed while writing: glider crash detection, proving every memory-path variant, and patience on legs that pause midway.

Now wiring the machinery into the world's rules.

Next, the course kit's helpers. Each one adds the machine, its static parts, the route marks and the bots' data in a single call.

The test course's geometry is clean, and the old route runner fails exactly the machine legs, as expected. Now I'll teach `mapcheck` to prove them with the bots' own pilot.
