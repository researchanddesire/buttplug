# Cable harnesses

The device has three installed harnesses and one bench cable. Their WireViz
sources are in [`cables/`](../cables/README.md); the generated child BOMs,
diagrams and pictures are in `mfg/cables/`.

| Harness | Source in `cables/` | Child BOM |
| --- | --- | --- |
| 3-wire protected pack into J2 | `pack-one-board.yml`; the pack's factory JST SH 3P plug into the SM03B header, nothing bought | [TSV](../mfg/cables/pack-one-board.bom.tsv) |
| Motor | `motor-one-board.yml`; J3 SH2 to the NFP-E1015 leads | [TSV](../mfg/cables/motor-one-board.bom.tsv) |
| Tip NTC | `tip-one-board.yml`; J5 SH2 to the TDK glass bead | [TSV](../mfg/cables/tip-one-board.bom.tsv) |
| Bench service | `service-one-board.yml`; J4 SH6 to the programming fixture, not a product part | [TSV](../mfg/cables/service-one-board.bom.tsv) |

Blanks are 120 mm (motor) and 160 mm (tip) of starting stock: the modelled
path plus 20 mm. The service cable is 150 mm. The pack leads are the pack's
own. Plug the pack into J2 after the cap is threaded, and check its pinout
with a meter first. See the [source README](../cables/README.md) for each
harness's pinout and the open bend-radius question.
