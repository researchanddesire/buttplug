from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageChops, ImageOps

mech = Path("mech/renders")
stage = Path("build/mech/compass-magnetic-key-trial/renders")
bg = (31, 31, 39)
ink = "#f5f7fb"
sub = "#b9c6d6"
accent = "#ffb556"
font_path = Path("/System/Library/Fonts/Supplemental")
def font(size, bold=False):
    return ImageFont.truetype(str(font_path / ("Arial Bold.ttf" if bold else "Arial.ttf")), size)
heading = font(49, True)
overline = font(23, True)
panel_title = font(29, True)
body = font(22)

out = Image.new("RGB", (1480, 1388), "#141720")
draw = ImageDraw.Draw(out)
draw.text((52, 33), "COMPASS  /  MECHANICAL FIT TRIAL", font=overline, fill=accent)
draw.text((50, 69), "Protected magnetic cable head", font=heading, fill=ink)
draw.text((52, 132), "Saved geometry compared at nominal seating, the known wrong approach, and right peel.",
          font=body, fill=sub)

panels = [
    ("Accepted head", "Seated on the four flush lands",
     "Existing side guides, bottom toe and right peel tab.", mech / "CompassMagneticCable.iso.png"),
    ("Upper key trial", "Seated on the same device",
     "Orange bridge follows the upper edge. Controls stay clear.", mech / "CompassMagneticCableKeyTrial.iso.png"),
    ("Accepted head · wrong approach", "270° rotation · +9 mm X · +9 mm Z",
     "Cable GND can reach the plug’s 5 V land.", mech / "CompassMagneticCableKeyTrialAcceptedWrong.front.png"),
    ("Trial key · wrong approach", "Same rotation and offset",
     "1.09 mm nominal tip gap at the rigid cover backstop.", mech / "CompassMagneticCableKeyTrialBlocked.front.png"),
    ("Right-tab peel", "25° illustration of the sampled release path",
     "Nominal 5 V contact separates before GND.", mech / "CompassMagneticCableKeyTrialPeel.iso.png"),
    ("Cable head packaging", "Cover removed · view from the mating side",
     "Teal diaphragms drive separate KMR7 switches.", stage / "PackagingMatingFace.iso.png"),
]
for i, (title, subtitle, caption, path) in enumerate(panels):
    x = 50 + (i % 2) * 696
    y = 184 + (i // 2) * 380
    draw.rounded_rectangle((x, y, x + 676, y + 356), 16, fill=bg, outline="#353a46", width=2)
    draw.text((x+23, y+18), title, fill=ink, font=panel_title)
    draw.text((x+24, y+56), subtitle, fill=sub, font=body)
    im = Image.open(path).convert("RGB")
    diff = ImageChops.difference(im, Image.new("RGB", im.size, im.getpixel((0,0)))).convert("L")
    bbox = diff.point(lambda p: 255 if p > 8 else 0).getbbox()
    crop = im.crop(bbox)
    crop = ImageOps.contain(crop, (628, 217), Image.Resampling.LANCZOS)
    out.paste(crop, (x+(676-crop.width)//2, y+86+(217-crop.height)//2))
    draw.text((x+23, y+318), caption, fill=accent if i == 3 else sub, font=body)
draw.text((52, 1339), "Rigid CAD pose samples. Key strength, magnetic retention and sealed operation require bench verification.",
          font=body, fill=sub)
out.save(mech / "CompassMagneticCableKeyTrial.comparison.png")
