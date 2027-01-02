# App Store page, draft

For the iPhone version. Nothing may promise what the iPhone build doesn't have, so compare the list with the build before sending it in.

| Field | Limit | Text |
|---|---|---|
| Name | 30 | {NAME} |
| Subtitle | 30 | Surfers, towers, silly cars |
| Keywords | 100 | `tower,defense,roguelike,survivor,buggy,racing,arcade,drift,funny,shark,waves,boss,offline,merge` |
| Promotional text | 170 | The surfers want the perfect wave, and your water tank is in the way. Grab a buggy, a squirt gun and a lifeguard who takes the job too seriously. |
| Category | | Games: Action, then Racing |
| Price | | One price, no adverts, no purchases inside |

## Description

> The surfers want the perfect wave. Your giant water tank is in the way.
>
> They come by the hundreds. You have a buggy, a squirt gun, and the right to build whatever you like beside the road.
>
> DRIVE. Ram them, drift around them, flip over them. Your weapons fire on their own.
>
> BUILD. Pause at any moment and put up towers: a giant fan, a freezer, a lifeguard. Each one grows along paths you choose.
>
> MERGE. Two weapons and the right effect become one you can't look away from: nuclear ducks, a drive-in cinema, a shark tornado.
>
> RACE. Beat maps to open arcade races with rivals, shortcuts and banana boards.
>
> 8 maps. 15 cars. 15 drivers. 30 weapons. 7 races. Endless mode.
>
> Pay once. No adverts, no purchases, no account. Plays offline.
>
> The game has bright flashes and fast pictures. Calm, in the settings, shows fewer of them.

## Age questions

Answer for the whole game: cartoon or fantasy violence is frequent and mild. Everything else is none: realistic violence, horror, sexual content, bad language, alcohol, gambling, contests, web access, chat, content by users, adverts. Loot boxes: none for money. Apple works out the age from that.

## Privacy answers

**Data Not Collected**, as long as the app sends nothing to us or to others. That stays true with saves in the player's own iCloud and with Game Center, which Apple runs. It stops being true with crash reports that go to us, statistics or online play.

**Advertising ID: no, and nothing asks for tracking.** Checked on 2 January 2027 in the source of Unreal 5.9 and the settings of the iPhone version:

- Apple's AdSupport is in the app because Unreal's `Core` always links it (`Core.Build.cs`). Our own code doesn't touch it.
- One function in Unreal could read the ID, `GetUniqueAdvertisingId`, and nothing in the engine or the game calls it. The plug-ins for Facebook, TapJoy and Adjust, which also use AdSupport, are not in the game.
- `bEnableAdvertisingIdentifier=False` in `IOSEngine.ini` is right, but it may do less than it says: Epic delivers `Core` ready-made, and Epic's own default is True. Even then the ID would be [all zeros](https://developer.apple.com/documentation/adsupport/asidentifiermanager/advertisingidentifier), because the game never asks for permission to track.
- Once per finished app, on the Mac: `strings -a <app>/WipeoutBuggy | grep -i advertisingIdentifier`. No line means that not even the unused function is left. A line changes no answer, but explains a question from Apple.

Apple also wants a privacy manifest in the app, naming why it uses things like file times, free disk space and saved settings. Ours is `Game/Build/IOS/Resources/PrivacyInfo.xcprivacy`: no tracking, no collected data, and the same reasons for those functions as in Unreal's own file.

- Unreal packs it by itself (`AdditionalPrivacyInfoIOS` in `BaseEngine.ini`, `XcodeProject.cs`). It should end up at the top of the app, which is [where Apple looks for it](https://developer.apple.com/documentation/bundleresources/adding-a-privacy-manifest-to-your-app-or-third-party-sdk).
- **It doesn't replace Unreal's file.** That one is copied with its folder, so it should be in `UEMetadata`. It says that Unreal collects how the game is used, gameplay content linked to the person, and crashes. That describes what Unreal can do, not what this game does. Apple's page doesn't say how it treats such a second file, only that every one has to be valid. So if Apple's privacy report or a reviewer names those three, that's where they come from.
- On the Mac, once per package: `find <app> -name PrivacyInfo.xcprivacy` has to show ours at the top, and `plutil -lint` has to accept each one.

## License agreement

It has to go in as a custom one: App Information → License Agreement → Edit, for all countries, as plain text. Paste [our agreement](<../../Game/Store/License agreement.txt>) and then the part below, which only belongs in the App Store. Apple's [minimum terms](https://www.apple.com/legal/internet-services/itunes/appstore/dev/minterms/), compared on 2 January 2027:

| Apple wants | In our agreement | In the part below |
|---|---|---|
| 1. It's between us and the player, not with Apple, and we answer for the game | Half: Apple isn't named | Yes |
| 2. Not transferable, on Apple devices the player owns or controls, and Family Sharing works | Half: "on as many devices as the store allows" | Yes |
| 3. Support is our job, not Apple's | No | Yes |
| 4. Apple refunds the price if a warranty isn't met, and owes nothing else | No | Yes |
| 5. Claims about the game go to us. Our liability isn't limited further than the law allows | Only the second half | Yes |
| 6. We answer if somebody says the game breaks their rights | No | Yes |
| 7. The player isn't in a country under a US embargo or on a US list | No | Yes |
| 8. Our name, address, phone number and email | No | Filled in **only in App Store Connect, never here** |
| 9. The player keeps to other contracts that apply | Half: only the store's terms | Yes |
| 10. Apple may enforce the agreement | No | Yes |

**Number 8 makes them public in every country,** because the agreement is linked on the store page. A lawyer should read the whole text before it goes in.

```
10. ONLY FOR THE GAME FROM THE APP STORE

Apple. This agreement is between you and us only, not with Apple. We, not
Apple, are responsible for the game and what is in it. Where this agreement
and the Apple Media Services Terms and Conditions disagree about how you may
use the game, Apple's terms count.

Your license. You can't transfer it to anybody else. You may use the game on
any Apple-branded products that you own or control, as the Usage Rules in the
Apple Media Services Terms and Conditions allow. Other accounts connected with
yours through Family Sharing or volume purchasing may use it too.

Support. We alone are responsible for maintenance and support. Apple has no
obligation whatsoever to provide any.

Warranty. We alone are responsible for any warranty, whether we gave it or the
law implies it, as far as it isn't effectively excluded. If the game doesn't
meet a warranty that applies, you may tell Apple, and Apple will refund the
price you paid for it. To the maximum extent permitted by law, Apple has no
other warranty obligation whatsoever for the game. Any other claims, losses,
liabilities, damages, costs or expenses because it doesn't meet a warranty are
our responsibility alone.

Claims. We, not Apple, are responsible for claims by you or others about the
game or about having or using it. That includes product liability, claims that
the game doesn't meet a legal or regulatory requirement, and claims under
consumer protection, privacy or similar laws.

Rights of others. If somebody claims that the game, or your having and using
it, infringes their intellectual property rights, we, not Apple, are solely
responsible for the investigation, defense, settlement and discharge of that
claim.

Where you are. You confirm that you are not in a country that is subject to a
U.S. Government embargo or that the U.S. Government has designated as a
"terrorist supporting" country, and that you are not on any U.S. Government
list of prohibited or restricted parties.

Other contracts. When you use the game you must keep to the terms of others
that apply to you, such as your contract for mobile data.

Apple's rights. Apple and its subsidiaries are third party beneficiaries of
this agreement. Once you accept it, Apple has the right, and is deemed to have
accepted the right, to enforce it against you.

Questions, complaints and claims go to:
{name}
{address}
{phone number}
{email address}
```

## Notes for Apple's review

> The game needs no account and no internet. It starts with a tutorial of about 7 minutes, which can be skipped with the same reward. Races open after winning maps. To see one quickly: {how the iPhone build opens one}. The first start asks about flashing lights.

## Selling in the EU

Apple shows the address, phone number and email address of a trader on the store page in the EU. That is the owner's choice and data, so it is only entered in App Store Connect.
