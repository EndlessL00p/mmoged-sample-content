"""Convert the verified Poly Haven cache to source PNGs with Pillow."""
from pathlib import Path
from PIL import Image, ImageDraw
import random
import sys

sys.dont_write_bytecode = True
from Fetch import ASSETS

root = Path(sys.argv[1])
nature = Path(__file__).resolve().parents[2]/'Nature'


def sprays(colour,alpha):
    # Repack scanned leaf silhouettes into four branch cards at half-tile size.
    rng = random.Random(17)
    atlas = Image.new('RGBA',(2048,2048),(65,82,32,0))
    colour.putalpha(alpha)
    leaves = [colour.crop((i*350,0,(i+1)*350,1070)) for i in range(5)]
    for tile in range(4):
        card = Image.new('RGBA',(1024,1024),(66,83,31,0))
        draw = ImageDraw.Draw(card)
        for direction in (-1,0,1):
            tip = 512+direction*275
            draw.line((512,1000,tip,260+abs(direction)*140),(91,76,44,255),10)
            for j in range(9):
                side = 1 if j%2 else -1
                t = .14+.105*j
                x = 512+(tip-512)*t
                y = 1000-(740-abs(direction)*140)*t
                angle = -direction*19+side*rng.uniform(22,73)
                leaf = rng.choice(leaves).resize((rng.randint(86,119),rng.randint(207,283)))
                leaf = leaf.rotate(angle,Image.Resampling.BICUBIC,expand=True)
                import math
                u = x-98*math.sin(math.radians(angle))
                v = y-98*math.cos(math.radians(angle))
                card.alpha_composite(leaf,(round(u-leaf.width/2),round(v-leaf.height/2)))
        atlas.paste(card,(tile%2*1024,tile//2*1024))
    return atlas


for key in ASSETS:
    name = key.title().replace('_','')
    folder = nature/name
    folder.mkdir(exist_ok=True,parents=True)
    def load(channel):
        return Image.open(root/key/'textures'/f'{key}_{channel}_2k.jpg').convert('RGB').resize((2048,2048))
    for src,suffix in [('diff','colour'),('nor_gl','n'),('arm','orm')]:
        image = load(src)
        if suffix == 'colour' and 'shrub' in key:
            image.putalpha(Image.open(root/key/'alpha.png').convert('L').resize(image.size))
        image.save(folder/f'{name}_{suffix}.png')
    if 'tree' in key:
        atlas = sprays(load('leaves_diff'),Image.open(root/key/'alpha.png').convert('L').resize((2048,2048)))
        atlas.save(folder/f'{name}Leaves_colour.png')
        for suffix,colour in [('n',(128,128,255)),('orm',(255,178,0))]:
            Image.new('RGB',atlas.size,colour).save(folder/f'{name}Leaves_{suffix}.png')
