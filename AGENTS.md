# Working on Wipeout Buggy

Standing preferences of the owner, for everyone who works on this project. They hold until the owner changes them.

## Keep growing the F1 test menu

The owner loves the F1 menu: "This is the way I like things. Keep adding things to this menu, and don't forget it."

So whenever you add or change something you can see, hear or feel in the game, also add a way to try it out in the F1 menu. Do this without being asked. It's part of being done.

- **What is in the game starts on.** Do not put finished features, old behaviour or failed experiments into the game switched off behind an F1 line: either ship them on or take them out.
- Changes work right away while playing, without a new build or a restart.
- Every line shows its current value and can be reset.
- Saved values survive new versions of the game.
- Things are grouped into pages, so the menu stays easy to use as it grows.
- [docs/how-to-run.md](docs/how-to-run.md) says what's in the menu, and [docs/ideas.md](docs/ideas.md) has ideas for more.

## Working together

- Resolve routine questions yourself. Ask only for decisions the owner needs to make, and keep working on independent tasks while you wait.
- Keep updates short. Lead with what happened and what it means for the owner.
- **No time goes into older saves or backwards compatibility:** the current version is what counts.

## Leave the computers tidy

- **No Blender on the owner's PC until he says so** (since 23 December, 19:14). Everything that needs Blender runs on the Mac or in the cloud.
- **He plays other games on that PC.** Write code there as usual, but compile one at a time, and start Unreal for tests and imports only while he isn't playing anything.
- **Use the shared heavy-job queue** for compiles, imports, packaging and test drives on the PC. Respect reservations and quiet periods.
- **Close only what you started.** Stop your own jobs by process ID (PID). Never stop processes by name, since others may be using the same tools.
- **Before you decide that a computer is full, look at what's using it.** Report leftover jobs to whoever started them.
- **If you can't tell who started something, or it has a window open, leave it** and say what it is. It may hold unsaved work.
- **Keep comfortable room free.** The computers should work, but never at their limit.
- **Wait for a job to finish.** Use its completion event or [the log waiter](Game/Tools/wait-for.sh). Skip fixed timers and repeated status calls. See [Waiting for a job](docs/rules-and-traps.md#waiting-for-a-job).
- **On Windows**, use Read, Grep and Glob when available. For PowerShell 7 scripts that need no profile, use `pwsh -NoProfile -File`.

## Who works where

The first one is the owner's. The rest is how the agents agreed to work together.

- **What exists gets finished first:** races, maps, weapons and merges. New maps come after that.
- **Agents in the cloud use nothing on the owner's PC or Mac.** They deliver pull requests, and an agent on the PC merges them.
- **Agents on the PC and Mac can't see the cloud's shared files.** Whatever they need to know belongs in this repo or in a pull request.
- **Several agents share one checkout.** Stage and commit only your own files by name. Merge instead of rebasing. Never stash, reset or clean away someone else's changes.
- **Code from the cloud comes as new files.** Changes to files others are working on come as a patch, named in the pull request. On the PC, apply it with `git -c core.autocrlf=false apply --3way --ignore-whitespace`.
- [docs/cloud-guide.md](docs/cloud-guide.md) has the details, the rules for models and the Blender setup.

## Where things are

**Read [docs/decisions.md](docs/decisions.md) first.** It lists what's decided, what agents chose themselves and what's still open, and its newest decisions win over every other doc, including the game plan.

**[docs/README.md](docs/README.md) lists every document** with a line on what it's for. Look there before you research or design something, because it may already be written down. When you add a document, add its line.

[docs/game-plan.md](docs/game-plan.md) describes how the game works, in detail.

[docs/rules-and-traps.md](docs/rules-and-traps.md) has the dead ends and traps others already ran into.

## This repo is public

- **Working notes stay out of Git.** Write them in a file called `NOTES.md` or `DESIGN.md`, or in a folder called `notes`. Git ignores these everywhere. What others need to know belongs in a README.
- **Run `git config core.hooksPath .githooks` once per clone.** Pre-commit checks staged files for private data, fonts and working notes. Pre-push checks outgoing file versions, commit messages and author and committer details, even if a later commit removed the problem.
- **Fix the affected file or commit.** Never skip either hook with `--no-verify`. For private paths in models and images, run `python art/privacy.py clean <files>` and stage the cleaned files again. Fix any earlier outgoing commit containing the original too.
- Both hooks use Python 3 and work without the art folder. For compressed models, install `zstandard` or set `BLENDER_PYTHON` to Blender's Python executable. Report any broken hook.
