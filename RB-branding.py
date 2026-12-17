"""Generate RB Support brand assets from the reviewed master artwork.

Run from the root of the RB Remote Support source tree with Pillow installed.
No network access or changes to remote-session code.
"""
from pathlib import Path
from PIL import Image, ImageChops

ROOT = Path(__file__).resolve().parent
RES = ROOT / "res"
ASSETS = ROOT / "flutter/assets"
WIN = ROOT / "flutter/windows/runner/resources"
if not (ASSETS.is_dir() and WIN.is_dir() and (ROOT / "flutter/pubspec.yaml").is_file()):
    raise SystemExit("Run in the RB Remote Support source tree")

master = Image.open(RES / "RB-SUPPORT-master.png").convert("RGB")
mask = ImageChops.difference(master, Image.new("RGB", master.size, "white")).convert("L").point(lambda x: 255 if x > 40 else 0)
bounds = mask.getbbox()
if not bounds:
    raise SystemExit("Missing logo artwork")
master = master.crop(bounds)

def canvas(size, padding):
    width, height = size
    scale = min((width - 2*padding) / master.width, (height - 2*padding) / master.height)
    img = master.resize((max(1, round(master.width*scale)), max(1, round(master.height*scale))), Image.Resampling.LANCZOS)
    result = Image.new("RGB", size, "white")
    result.paste(img, ((width-img.width)//2, (height-img.height)//2))
    return result

for name in ("logo.png", "logo_light.png", "logo_dark.png"):
    canvas((240, 120), 6).save(ASSETS / name, optimize=True)
icon = canvas((512, 512), 28)
icon.save(ASSETS / "icon.png", optimize=True)
canvas((1024, 1024), 56).convert("RGBA").save(RES / "icon.png", optimize=True)
for name, side in (("32x32.png",32), ("64x64.png",64), ("128x128.png",128), ("128x128@2x.png",256)):
    canvas((side,side), max(1, round(side*.05))).save(RES / name, optimize=True)
sizes=[(16,16),(24,24),(32,32),(48,48),(64,64),(128,128),(256,256)]
for target in (WIN / "app_icon.ico", RES / "icon.ico", RES / "tray-icon.ico"):
    icon.save(target, sizes=sizes)
print("RB Support logo assets generated successfully.")
