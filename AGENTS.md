# Working on Wipeout Buggy

Standing preferences of the owner, for everyone who works on this project. They hold until the owner changes them.

## Keep growing the F1 test menu

The owner loves the F1 menu: "This is the way I like things. Keep adding things to this menu, and don't forget it."

So whenever you add or change something you can see, hear or feel in the game, also add a way to try it out in the F1 menu. Do this without being asked. It's part of being done.

- Changes work right away while playing, without a new build or a restart.
- Every line shows its current value and can be reset.
- Saved values survive new versions of the game.
- Things are grouped into pages, so the menu stays easy to use as it grows.
- [docs/how-to-run.md](docs/how-to-run.md) says what's in the menu, and [docs/ideas.md](docs/ideas.md) has ideas for more.

## Leave the computers tidy

- **No Blender on the owner's PC until he says so** (since 23 December, 19:14). Everything that needs Blender runs on the Mac or in the cloud.
- **He plays other games on that PC.** Write code there as usual, but compile one at a time, and start Unreal for tests and imports only while he isn't playing anything.
- **Close what you started.** Before you finish, stop every Blender, Unreal, server and watcher of yours that's still running.
- **Before you decide that a computer is full, look at what's using it.** Close leftovers from agents that have finished.
- **If you can't tell who started something, or it has a window open, leave it** and say what it is. It may hold unsaved work.
- **Keep comfortable room free.** The computers should work, but never at their limit.

## Where things are

**Read [docs/decisions.md](docs/decisions.md) first.** It lists what's decided, what agents chose themselves and what's still open, and its newest decisions win over every other doc, including the game plan.

[docs/game-plan.md](docs/game-plan.md) describes how the game works, in detail.

## This repo is public

- **Working notes stay out of Git.** Write them in a file called `NOTES.md` or `DESIGN.md`, or in a folder called `notes`. Git ignores these everywhere. What others need to know belongs in a README.
- **Run `git config core.hooksPath .githooks` once per clone.** It stops commits with private folder paths, font files or working notes.
