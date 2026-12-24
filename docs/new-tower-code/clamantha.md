# Clamantha, the bank

Data name `Bank`. **Not compiled.** This guide is about the first version, with a stand-in. The real parts and moves come with [finished-models.md](finished-models.md). Files: `ClamAct.h`, `ClamAct.cpp`, `ClamPage.cpp`. Hooks: [clamantha.patch](clamantha.patch), the last one. [Back to the overview](README.md)

She takes XP 6 seconds before it vanishes and pays it back with interest. The design says it too: **she's the riskiest of the five for balance,** so build her last.

## Hooks

| File | Where | What |
|---|---|---|
| `RoundGame.cpp` | `MoveDrops`, where old XP goes | `FClam::Takes` in the last 6 seconds |
| `RoundGame.cpp` | `CanBuild`, `PayUpgrade`, `PayRepair`, `HasAffordable` | `FClam::Purse` instead of `Xp`: your XP and her credit |
| `TowerActor.cpp` | `Price` | `FClam::Price`, her coupons |
| `RoundScreens.cpp` | The cards, `ChooseCard` and the buy button | The same two, so the screens say what the game does |
| `RoundTest.cpp` | `Shop`, and the way to a repair | The same purse for the automatic players |
| `TowerAct.cpp` | Above and in `FTowerAct::For` | `MakeClam` |
| `SoundBoard.cpp`, `TowerLooks.inl` | As for the others | Her cues and her card |
| The four tables in `data`, `data/README.md`, `docs/how-to-run.md` | New rows | From the design |

**If you add another place that compares XP with a price, use `FClam::Purse` there.**

## Test

1. "Drop 50 XP next to her" and wait 19 seconds without picking them up. They fly into the shell and the pile grows.
2. Pick some up before. She gets only the rest.
3. Drive past within 14 m: 10% more comes back, and the F1 page counts it. At the end of a wave she pays by herself.
4. With 120 in the vault the rest vanishes as usual.
5. Knock her out: half of it lies around her, the other half is still there after the repair. Replace her: all of it is yours at once.
6. Savings 4: a sticker over towers within 50 m, and their upgrades cost 10% less, on the button too. Her own don't.
7. Savings 5: a tower is repaired 10 seconds after it was knocked out, once in each wave.
8. Savings 6: after a wave the least upgraded tower gets a free upgrade. Only one, also with two banks.
9. Loan shark 2: spend down to −150. Below zero you can't buy anything, and what you earn goes there first. **Look at how the screens write a negative number.**
10. Loan shark 3: "Send the shark". Tier 5: three people next to his victim take more damage and lose their armor. Tier 6: a contract takes a tenth, 3% from a boss.

## Good to know

- **Pieces:** `Pile_1` to `Pile_4`. I chose `Clam_Star`, `Xp_Sack`, `Loan_Shark`, `Contract` and `Coupon`. The shark plays `Walk` and `Shark_Bite`.
- A free upgrade leaves what's in the tower's own bar alone, like every free upgrade does (`FreeUpgrade`). Only paying empties it.
- Her shark, the contract and the shell leave kites in the air alone. The design doesn't say.
- `Wear(..., true)` takes armor off. Gear and pots from the pull request about rubber and tough surfers need a line of their own there.
