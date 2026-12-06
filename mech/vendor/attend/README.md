# ATTEND magnetic cable interface (vendor models)

The device charges and updates through a catalog magnetic USB cable from ATTEND Technology
(Taiwan, distributed by Digi-Key). These are the vendor's own 3D models, downloaded 2026-12-06.
Check ATTEND's terms before publishing them; the drawings are referenced, not copied.

| File | Part | Role | Source |
| --- | --- | --- | --- |
| `303C-C4115-30-04_C_2.step` | ATTEND 303C-C4115-30-04, machine pin magnetic, 4P, H4.15, pitch 3.0, 20u" Au | Device-side receptacle (flat targets and two magnets), flush in the dock face | attend.com.tw product 448 (3D zip) |
| `303C-321018-30-04_C_1.step` | ATTEND 303C-321018-30-04, pogo pin magnetic, 4P, H4.6, pitch 3.0 | The spring-pin block inside the cable head | attend.com.tw product 449 (3D rar) |

Cable: **ATTEND US-4P4P-2148002**, USB 2.0 A plug to 4-pin magnetic pogo head, 760 ± 20 mm,
4 conductors (8 × 0.08 mm), drawing rev 3 (2023-10-26, "corrected pin out").
Digi-Key 4827-US-4P4P-2148002-ND. Datasheet:
https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/8897/US-4P4P-2148002.pdf

Receptacle drawing: https://www.attend.com.tw/data/download/file/1789085730274120603.pdf
Spec (both parts, 303C series): https://www.attend.com.tw/data/download/file/303C-C4115-30-04_Spec.pdf
Pogo drawing: https://www.attend.com.tw/data/download/file/303C-321018-30-04_B_1.1.pdf

## What the models say (model frame, mm)

Both models share one housing: a 21.9 x 5.8 stadium face flange 1.0 thick, a 20.0 x 4.5 body
behind it and a narrower back. In the STEP frame the face is at y = -2.842 (normal -y) and the
pin row runs along x at z = -4.166.

| Feature | Receptacle 303C-C4115-30-04 | Pogo 303C-321018-30-04 |
| --- | --- | --- |
| Face plane | y -2.840; targets flush (y -2.842), dia 1.5 | y -2.840; pins proud to y -3.201 in the model (0.55 free per drawing, full stroke 0.6, 40 +/- 20 gf at 0.4) |
| Pin x (pitch 3.0) | -3.769, -0.768, 2.234, 5.235 | same |
| Magnets (dia 3.0, N48, Ni) | x -7.271 (N) and 8.737 (S), 16.0 apart | x -7.271 (N) and 8.737 (S) |
| Pin 1 | x -3.769, at the N magnet and the locating peg | at the S magnet (x 5.235) |
| Back | pin collars to y 0.31 (3.15 from the face), tails dia 0.5 to y 1.26, magnets to y 1.26 (4.1), peg to y 1.31 | same housing |
| Locating peg | dia 0.5 at x -5.267, z -2.73 (PCB hole dia 1.0) | same |

Face to face, the cable's S magnet lands on the receptacle's N magnet and pin 1 on pin 1; turned
the wrong way the magnets repel. Mated, the faces touch and each pogo pin is pressed 0.55 mm.

Pin assignment (cable drawing rev 3): 1 VBUS (red), 2 D- (yellow), 3 D+ (green), 4 GND (blue).

The receptacle's magnets are NdFeB N48: never reflow it. ATTEND draws it for hand soldering only.
