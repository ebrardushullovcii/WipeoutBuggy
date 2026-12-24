# Norbert, the signpost

Data name `Signpost`. **Not compiled.** This guide is about the first version, with a stand-in. The real parts and moves come with [finished-models.md](finished-models.md). Files: `NorbertAct.h`, `NorbertAct.cpp`, `NorbertPage.cpp`. Hooks: [norbert.patch](norbert.patch), after Tank Topps's. [Back to the overview](README.md)

He sends people the long way, past your other towers. It's no push and no stop: they walk at their own pace, only somewhere else.

## Hooks

| File | Where | What |
|---|---|---|
| `CrowdTricks.cpp` | `ACrowd::MoveTricked`, before `bBack` | `FNorbert::Leads` says where to, and the crowd walks there. Without it his signs do nothing |
| `TowerAct.cpp` | Above and in `FTowerAct::For` | `MakeNorbert` |
| `SoundBoard.cpp`, `TowerLooks.inl` | As for the others | His cues and his card |
| The four tables in `data`, `data/README.md`, `docs/how-to-run.md` | New rows | From the design |

## Test

1. Three other towers next to each other, and Norbert before them. With "Show the detours" on, up to 10 people turn off every 6 seconds and walk past those towers.
2. After the detour they go back to the nearest place on their road and on to the tank. **They need about 35 m of free ground.** Where there's less than 8 m, he points another way.
3. Nobody walks into the water, through a wall or off a bridge.
4. The same surfer turns off once per Norbert, and twice with two of them. Not closer than 28 m to the tank.
5. Drive past him within 14 m, faster than 5 m/s. The big arrow turns the way you drive, and for 15 seconds people go there. Only if it doesn't bring them much closer to the tank.
6. Scenic route 3: they go round in a circle for 7 seconds first. Tier 4: they come out behind each other. Tier 6: everybody within 60 m goes round.
7. Rush hour 2: they slip on the white line, and then walk on.
8. Rush hour 3: "One bus now". It drives through the crowd, hits everybody once and doesn't stop your car. Tier 4: they stand together first, and the bus comes when they do.
9. Rush hour 6: six buses from all sides.
10. Knock him out: everybody he sent away goes to the tank again.

## Good to know

- **He's strongest when people can walk anywhere.** On fixed roads he mostly sends them back or into the grass. After a detour they get `GoHome`, so your new way of walking should take over there.
- **Pieces:** `Sign_Ground` (also the signs that fall), `Guide_Umbrella`, `Bus`, `Bus_Double`. The bus plays `Drive`.
- `RushDamage` is 3,800 in the table and each bus does half of it. That's how it was on the test bench, and the design says 1,900.
- The bus drives in a straight line, through houses too.
- Heaps for the bus are an attraction of their own kind, `BusStop`.
