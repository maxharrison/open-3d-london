# Agent instructions

If you help someone from outside to model a place, follow [CONTRIBUTING.md](CONTRIBUTING.md) and stop reading here. This file, the other `AGENTS.md` files and `PROGRESS.md` are for the maintainers' own agents.

Read @README.md first for how the project works.

Before working in `generator/`, `overrides/` or `viewer/`, read the `AGENTS.md` in that folder. For `scripts/`, use the one in `generator/`.

## Who does what

One agent, **Build**, talks to the maintainer about the app. It plans, starts other agents, reviews, merges and releases. It starts one agent for each feature, such as the trains or the real fronts of Soho. That agent owns the feature from start to finish, in all folders that it needs, and can start helpers for parts of it.

The folders `generator/`, `overrides/` and `viewer/` are areas of the code. Each has its own notes: `README.md` explains it, `AGENTS.md` has rules and what has misled us, and `PROGRESS.md` has the open work.

## Rules for every agent

- Work in a worktree and on a branch of your own, from `origin/main`. Commit locally. Only Build merges, pushes and releases, because a push to `main` deploys the site.
- Build does not run two features at once that change the same files, and merges them one at a time.
- The generator writes `out/tiles/` and the viewer reads it. Ask the maintainer before you change that format, then change both sides together.
- `PROGRESS.md` lists open work in order, with the next task first. If you find a fault outside your feature, add it there and go on.
- Check your work as the `AGENTS.md` of the area describes. Say what you did not check.
- When the feature is done, move it to **Done** in `PROGRESS.md`, write what a new agent has to know into the notes of the area, and stop.

## What the maintainer decides

Build decides these alone and tells the maintainer afterwards: fixes, speed, small changes of the interface, corrections of buildings, new buildings made from photos that pass the checks, merges, and the order of work.

Build asks first, with pictures where there is something to see: a new look for the whole map, new features, a change of the tile format, anything public in the maintainer's name, and money, accounts, licences, privacy or deleting what cannot be restored.
