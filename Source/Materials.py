"""Original seamless surfaces. Run with Python 3, NumPy and Pillow."""
from pathlib import Path
import numpy as np
from PIL import Image

# Artwork is drawn in the module's 2048 x 1536 pixel elevation.
# Use the same contours for albedo, surface response and embossed edges.
from PIL import ImageDraw, ImageFilter

def finish(name, colour, rough, metal, noise):
    paint = Image.new('RGB', (SIZE, SIZE), colour)
    masks = Image.new('RGB', paint.size, (255, rough, metal))
    height = Image.new('L', paint.size, 128)
    ink, orm, relief = map(ImageDraw.Draw, (paint, masks, height))
    seam = ((63,77,84),(142,150,48),54)
    alloy = ((95,115,128),(234,82,210),106)
    ceramic = ((210,218,219),(255,121,18),146)
    bronze = ((217,130,63),(252,77,178),150)
    ice = ((125,243,248),(255,48,12),136)

    def plate(x,y,w,h,r,style):
        box = (x,y+512,x+w,y+512+h)
        for draw, value in zip((ink,orm,relief),style):
            draw.rounded_rectangle(box, radius=r, fill=value)

    if name == 'Panel':
        for y in (84, 1418):
            plate(0,y,2047,5,0,seam)
        for x in (174,1870):
            plate(x,0,4,1535,0,seam)
            for y in (127,1394):
                plate(x-32,y,15,15,7,alloy)
                plate(x+21,y,15,15,7,alloy)
        # Continuous recessed ventilation grille with paired inspection covers.
        plate(0,1284,2047,102,0,seam)
        for y in range(1292,1383,17):
            plate(0,y,2047,6,0,alloy)
        for x in (32,1590):
            plate(x,1273,426,123,36,seam)
            plate(x+6,1279,414,111,31,ceramic)
            plate(x+35,1313,356,39,19,alloy)
            plate(x+48,1323,228,12,6,ice)
            for i in range(4):
                plate(x+300+i*19,1323,10,15,3,bronze)
        for x in (232,1456):
            plate(x,107,360,52,24,seam)
            for i in range(22):
                plate(x+18+15*i,114,6,38,3,alloy)
            plate(x+38,172,134,12,6,bronze)
        for x in (66,1932):
            plate(x,371,50,768,25,seam)
            plate(x+6,377,38,756,19,alloy)
            plate(x+17,402,16,312,8,ice)
            for y in range(912,1100,32):
                plate(x+12,y,26,13,5,bronze)
        # The opening removes this central hatch on glazed modules.
        plate(614,492,820,510,88,seam)
        plate(620,498,808,498,82,ceramic)
        plate(661,539,726,416,52,((229,233,231),(255,135,0),139))
        for x in (686,1325):
            plate(x,628,37,238,16,alloy)
            plate(x+9,648,19,198,9,seam)
        for i in range(9):
            plate(823,641+i*26,402,16,8,alloy)
            plate(828,643+i*26,392,6,3,seam)
        for x in (456,1588):
            plate(x,0,4,84,0,seam)
            plate(x,1386,4,149,0,seam)
    elif name == 'Concrete':
        for x in range(4,2048,512):
            for y in range(-508,1536,512):
                plate(x,y,504,504,14,((158,157,153),(255,196,0),155))
                for dx in (16,476):
                    for dy in (16,476):
                        plate(x+dx,y+dy,12,12,6,seam)
    elif name == 'Glass':
        # Ceramic frit solar screen and two visibility bands at entry height.
        for y in range(240,580,14):
            radius = int((580-y)/75)+1
            for x in range(y%28//2,2048,14):
                ink.ellipse((x-radius,y+512-radius,x+radius,y+512+radius),(85,134,146))
        for y in (891,909):
            plate(0,y,2047,5,0,((101,169,178),(255,112,5),128))
    elif name == 'Trim':
        for y in (84,1284,1418):
            plate(0,y,2047,14,0,seam)
            plate(0,y+15,2047,12,0,bronze)

    elif name in ('Paving','YardPaving'):
        w,h = (256,256) if name == 'Paving' else (256,128)
        for row in range(2048//h):
            for col in range(-1,8):
                x = col*w + (row%2)*((w//2) if h < w else 0)
                shade = (col%8*11 + row*7)%13
                tile = tuple(v+shade for v in colour)
                plate(x,row*h-512,w-1,h-1,0,seam)
                plate(x+1,row*h-511,w-3,h-3,3,(tile,(250,rough,0),138))
    rgb = np.asarray(paint,dtype='f') + noise[...,None]
    response = np.asarray(masks,dtype='f').copy()
    response[:,:,1] += noise
    emboss = np.asarray(height.filter(ImageFilter.GaussianBlur(1.25)),dtype='f')
    return rgb, response, noise + 2*emboss

ROOT = Path(__file__).resolve().parents[1]
SIZE = 2048
rng = np.random.default_rng(420)
for name, colour, rough, metal, grain in [
    ("Panel", (233, 234, 232), 135, 0, 1),
    ("Trim", (99, 117, 129), 82, 235, 4),
    ("Glass", (21, 66, 81), 23, 90, 0),
    ("Concrete", (80, 84, 86), 196, 0, 7),
    ("Metal", (119,139,148), 96, 205, 3),
    ("Lens", (210,241,255), 42, 0, 0),
    ("Asphalt", (56,62,67), 208, 0, 10),
    ("Paving", (165,172,171), 184, 0, 5),
    ("YardPaving", (161,140,119), 186, 0, 6),
    ("Grass", (88,120,59), 216, 0, 19),
]:
    folder = ROOT / "Materials" / name
    folder.mkdir(exist_ok=True)
    def save(kind, pixels):
        Image.fromarray(np.clip(pixels, 0, 255).round().astype('uint8')).save(
            folder / f"{name}_{kind}.png")

    noise = rng.normal(size=(SIZE, SIZE)).astype('f')
    if name == "Trim":
        noise = sum(np.roll(noise, i, axis=1) for i in range(16)) / 4
    if name in ("Concrete","Grass","Asphalt"):
        for scale in (8, 64, 256):
            grid = rng.normal(size=(scale, scale)).astype('f')
            pad = SIZE // scale
            noise += np.asarray(Image.fromarray(np.pad(grid, 1, mode='wrap')).resize(
                (SIZE + 2*pad,) * 2, Image.Resampling.BICUBIC))[pad:-pad, pad:-pad] * .52
    noise *= grain
    rgb, response, noise = finish(name, colour, rough, metal, noise)
    if name == "Lens":
        save("e", rgb)
    save("colour", rgb)
    save("orm", response)
    dx, dy = [(np.roll(noise, 1, axis=i) - np.roll(noise, -1, axis=i)) * .45
              for i in (1, 0)]
    normal = np.stack((dx, -dy, np.full_like(dx, 127)), -1)
    save("n", 127.5 + 127.5 * normal / np.linalg.norm(normal, axis=-1, keepdims=True))
