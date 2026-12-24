# Tank Topps, the shirt cannon

Data name `ShirtCannon`. **Not compiled.** This guide is about the first version, with a stand-in. The real parts and moves come with [finished-models.md](finished-models.md). Files: `ToppsAct.h`, `ToppsAct.cpp`, `ToppsPage.cpp`. Hooks: [tank-topps.patch](tank-topps.patch), after Sublet's. **`ToppsAct.cpp` needs this patch to compile** (`FSurfer::bOurs`). [Back to the overview](README.md)

Whoever gets a shirt fights for you until it shrinks. He **holds** them the way a bubble does, and his code moves them, so the crowd's own rules leave them alone.

## Hooks

| File | Where | What |
|---|---|---|
| `Crowd.h` | `FSurfer` | `bool bOurs` |
| `Crowd.h` | Both loops in `ACrowd::Near` | Leave out who is `bOurs`. So no tower, weapon or car finds them, and enemies walk through them |
| `Crowd.cpp` | First line of `ACrowd::Hurt` | Nobody can hurt them |
| `TowerAct.cpp` | Above and in `FTowerAct::For` | `MakeTopps` |
| `SoundBoard.cpp`, `TowerLooks.inl` | As for the others | His cues and his card |
| The four tables in `data`, `data/README.md`, `docs/how-to-run.md` | New rows | From the design |

## Test

1. 25 surfers next to him. Every 3 seconds a shirt flies, up to three people wear one, cheer for a moment and run to the nearest enemy.
2. They can't be hurt: shoot at them, drive through them, let every other tower work on them.
3. After 10 seconds the shirt shrinks: half of their full health is gone, they're dizzy, and then they walk to the tank again. **Nobody gets a second shirt.**
4. Drive within 25 m of them. They run after you, and join in when you lead them into a crowd.
5. **The end of the wave.** When only team members are left, all shirts shrink at once and the wave can end. This must never hang.
6. Kites come down when they get a shirt and stay down.
7. Team spirit 5: the nearest surfer puts the shirt on, once. Team spirit 6: everybody does the wave, and twelve shirts fly.
8. Star signing 3: one captain with gold on his shoulders. Tier 4: breakers and carriers. Look at a carrier that dies later: its crowd still has to come out.
9. Star signing 6 with every boss: he stands still for 6 seconds and everybody within 9 m is hurt. Then he goes on as before, also when he was charging.
10. Knock Topps out, replace him, restart. No shirt may stay behind.

## Good to know

- **Pieces:** `Shirt_Roll`, `Team_Shirt`, `Captain_Set`, `Shirt_Shrunk`, `Shirt_Boss`. The model brief wants the shirt on the crowd's skeleton. That belongs into `ACrowd::Draw`, like `Suit`. Until then shirts are drawn at people's feet and don't bend with them.
- They use `Run`, `Attack`, `Idle` and `Cheer` from the crowd. Putting on the shirt has no clip of its own.
- At most 30 of them on the whole map. The F1 page can change it.
- **Twins who get along** aren't on this branch, so there's no rule for them yet.
- A few places go through `Crowd->Surfers` without `Near`: Ice Age, the lightning that jumps, and Glare's noon. They can still pick a team member, but do no damage. Ice Age may draw ice on one.
