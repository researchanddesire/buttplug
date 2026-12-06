# PCB overview

![Device board, front](assets/pcb/pcb-front.jpg)

![Device board, back](assets/pcb/pcb-back.jpg)

The [electronics page](../developer-docs/docs/electronics.md) explains the device board, its connectors and pinouts.

| Board | Source | Assembly role |
| --- | --- | --- |
| Compass device | `boards/compass-one-board/compass-one-board.kicad_pro` | 52 × 20 × 1 mm four-layer board, populated on both sides; mounts to the rear-cover bosses |
| Cable head | `boards/compass-cable-head/compass-cable-head.kicad_pro` | Protection and fit reference for the magnetic charging cable head; not part of the device |

Use fabrication, assembly and placement files generated from the current
board. Follow the [assembly guide](assembly-guide.md) for access and
installation order, and [cable harnesses](cable-harnesses.md) for the pin
contracts.
