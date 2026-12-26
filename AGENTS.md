# Agent instructions

If you help someone from outside to model a place, follow [CONTRIBUTING.md](CONTRIBUTING.md) and stop reading here. This file, the other `AGENTS.md` files and `PROGRESS.md` are for the maintainers' own agents.

Read @README.md first for how the project works.

Before working in `generator/`, `overrides/` or `viewer/`, read the `AGENTS.md` in that folder. For `scripts/`, use the one in `generator/`.

## Rules for every stream

- Stay in your stream's folder. If a task needs a change in another stream, add it to that stream's `PROGRESS.md`.
- The generator writes `out/tiles/` and the viewer reads it. Agree any change to that format with the maintainer, then change both sides together.
- `PROGRESS.md` lists open work in order, with the next task first. If the user names no task, take the first one.
- Do one task at a time and check it as the stream's `AGENTS.md` describes. Then move it to **Done** at the bottom of `PROGRESS.md`, newest first. Give the date, what changed, how it was checked and any problems left.
