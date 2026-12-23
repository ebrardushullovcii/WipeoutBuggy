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

## Where things are

**Read [docs/decisions.md](docs/decisions.md) first.** It lists what's decided, what agents chose themselves and what's still open, and its newest decisions win over every other doc, including the game plan.

[docs/game-plan.md](docs/game-plan.md) holds the decisions about the game. If the docs disagree, it wins.

## This repo is public

- **Working notes stay out of Git.** Write them in a file called `NOTES.md` or `DESIGN.md`, or in a folder called `notes`. Git ignores these everywhere. What others need to know belongs in a README.
- **Run `git config core.hooksPath .githooks` once per clone.** It stops commits with private folder paths, font files or working notes.
