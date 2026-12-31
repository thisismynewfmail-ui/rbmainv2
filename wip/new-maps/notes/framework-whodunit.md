# framework-whodunit: what its agent said as it worked (173 steps)

I'll start by getting oriented in the worktree.

The registry files aren't in my worktree yet, so it probably started from an older commit than the shared branch. I'll check that branch.

Fast-forwarded cleanly, and the files are there now. Next is the world itself, starting with the rules in full.

The main design constraints are clear now. While I read the remaining pieces and before I edit anything, I'll run the baseline check in the background so I have a before/after comparison.

Understood: git stays inside my own worktree. I'll read the baseline result from its output file.

Now the server half: the `Twist` base class with its hooks, helpers, and the reusable pieces (walkers, phantom doubles, a trail for big creatures).

Now wiring it through `whodunit.py`. I'll apply the edits with a script that asserts each anchor matches exactly once, so nothing lands in the wrong place.

The models side is wired. Now the client half. A few signatures to check first.

Now the client kit itself: doubles, eased movers, bursts, rings, tints, and moving solids. All of it is available to any place's script through `api`.

Now the throwaway place itself, written as the guide's skeleton (small but complete: two levels, looped doors, a trapdoor, a door that can be blocked, a trail for a giant).

One nit: a backdrop building that happens to touch nothing, which is seed luck (worth a line in the guide). I'll adjust that and write the everything-at-once test twist plus its client script.
