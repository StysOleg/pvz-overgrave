# PvZ: Overgrave

**English** | [Русский](READMEru.md) | [Wiki (in Russian)](https://stysoleg.github.io/pvz-overgrave/)

A hardcore mod for the original Plants vs. Zombies by **Sunless Team**. Plants and zombies with new abilities, a new unlock order, 50 reworked levels and a grim new look.

## Install

1. Download [**Overgrave-Setup.exe**](../../raw/main/Overgrave-Setup.exe) (version 1.0, 14 MB).
2. Run it. The installer looks for the game next to itself and in the usual folders. If it finds nothing, choose the folder with "Browse...". It speaks English and Russian.
3. The mod goes into its own folder, `PvZ Overgrave`. Your original game stays as it was, and the mod keeps separate saves.

You need your own copy of Plants vs. Zombies, English version 1.0.0.1051. The Game of the Year edition on Steam will not work. The installer does not contain the game.

Version 1.0.0.1051 is the first release from 2009. Online stores now sell only the Game of the Year edition and Replanted, but the first release also came out [on disc](https://www.pcgamingwiki.com/wiki/Plants_vs._Zombies). Look for a second-hand box without "Game of the Year" on the cover, and ask the seller for the version number, because discs differ. To check your copy, right-click `PlantsVsZombies.exe`, then Properties, then Details.

Windows may say "Windows protected your PC", because the installer has no paid digital signature. Click "More info", then "Run anyway".

**Update:** run the new installer and pick the mod folder. Your saves are kept.

**Uninstall:** the "Remove the mod" button in the installer moves it to the Recycle Bin. Deleting the `PvZ Overgrave` folder works too.

## What is new

**Plants**

| Plant | Replaces | What it does |
|---|---|---|
| Blood Sunflower | Marigold | Double sun, but withers after four harvests |
| Debt-nut | Garlic | A free wall. If it gets eaten, you lose 100 sun |
| Overheated Pea | Split Pea | Fires faster and faster, then cools down for 10 seconds |
| Thorn-nut | Tall-nut | Wounds whoever bites it |
| Solar Pumpkin | Pumpkin | Pays sun while it is being eaten |

**Zombies**

| Zombie | Replaces | What it does |
|---|---|---|
| Editor | Newspaper Zombie | Without the paper he gets 900 health, bites five times harder and ignores cold |
| Mirror | Screen Door Zombie | Bounces peas back |
| Sapper | Jack-in-the-Box Zombie | Once he is badly hurt he lights his charge and nothing stops it |
| Thief | Digger Zombie | Steals sun while eating |
| Commander | Flag Zombie | Speeds up everyone in his lane |
| Undertaker | Catapult Zombie | Throws skulls at the most expensive plant in the lane |
| Grave Robber | Bungee Zombie | Steals a plant and 50 sun |
| Ice Hearse | Zomboni | Shoot it apart and a Conehead climbs out |
| Gardener | Peashooter Zombie | Plants he eats come back as zombies |
| Dancing Zombie | | Heals zombies in his lane |
| Gargantuar | | Throws the Imp after losing a quarter of his health |
| Balloon Zombie | | Flies in pairs and runs once the balloon is gone |
| Pogo Zombie | | Runs once the pogo stick is gone |

**Dr. Zomboss** pilots a robot made of bone and calls zombies from every zone. Each time he loses a third of his health he burns your most expensive plant, calls guards and speeds up.

Sun collects itself. Lawn mowers exist only in the first zone.

## Build

- `code/`: game changes and texts. `python3 build_overgrave.py <PlantsVsZombies.exe> <LawnStrings.txt> <output folder>`, needs `keystone-engine`.
- `code/test_overgrave.py`: checks. Needs `unicorn` and your game folder in the `PVZ_DIR` variable.
- `art/`: scripts that repaint pictures from your own copy of the game. The repository has no game files, only character previews for the wiki.
- `installer/`: the installer, written in Go. `go run ./pack <PlantsVsZombies.exe> <release folder> mod.dat`, then `GOOS=windows GOARCH=amd64 go build -o Overgrave-Setup.exe .`
- `wiki/`: `python3 wiki/build.py` builds the wiki into `docs/`.

## Who owns what

This is a free fan mod. Plants vs. Zombies, its characters and art belong to PopCap Games and Electronic Arts, who have nothing to do with this mod.
