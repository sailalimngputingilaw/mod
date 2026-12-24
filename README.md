# Aurablade (Forge 1.20.1)
## Build
- Local: JDK 17 + Gradle 8.8, run `gradle build`. Jar: build/libs/
- No setup: push this folder to a GitHub repo, open Actions, download the `aurablade-jar` artifact.
## Modpack
Forge 47.4.x + this jar + Epic Fight (1.20.1). Epic Fight supplies animations; press R for battle mode.
## Keys (rebindable)
J menu | G technique | H next technique | V cast | B next spell | N battle aura
## Progression
- Skill points: kill monsters; rank-ups give bonus points. Start with 3.
- Sword rank: kill tasks, counted for the active style with a sword in hand.
- Magic: read tomes in order (Vol 1-2 craftable, 2-4 found in structure chests).
- Aura: Advanced rank in any style, then buy the Battle Aura node.
## Commands (op)
/aurablade points <n> | rank <0-7> | reset
## Tweaking
Skills, rank tasks and spells are JSON in data/aurablade/aurablade_defs/ (override with a datapack).
To give another weapon an Epic Fight moveset: data/<modid>/capabilities/weapons/<item>.json
