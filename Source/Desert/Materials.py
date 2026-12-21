"""Generate seamless desert surfaces and a painted sign from original patterns."""
from pathlib import Path
from PIL import Image, ImageDraw
import numpy as np
from math import pi, cos, sin

root = Path(__file__).resolve().parents[2]/'Materials'
rng = np.random.default_rng(328)
N = 2048
y,x = np.mgrid[:N,:N].astype('f')

def noise(w,h):
    a = Image.fromarray(rng.normal(size=(h,w)).astype('f'))
    return np.asarray(a.resize((N,N),Image.Resampling.BICUBIC))

for name,color in dict(PalmLeaf=(87,117,48),Plaster=(243,236,220),Timber=(191,158,121),Canvas=(209,89,39),
                       Dust=(211,168,120),PackedEarth=(180,132,88),Boardwalk=(157,107,74),
                       Zellij=(23,94,98),Stucco=(249,223,183),Flagstone=(227,191,155),
                       Water=(38,122,118)).items():
    grain = noise(512,512)*3+noise(64,64)*4+noise(12,12)*5
    a = Image.new('RGB',(N,N),color)
    d = ImageDraw.Draw(a)
    rough = 194
    if name=='Plaster':
        grain += noise(5,90)*3+noise(2,560)*1.7
    if name in ('Timber','Boardwalk'):
        grain += noise(8,750)*7+noise(3,96)*9+4*np.sin(y*.42+noise(8,28)*6)
        if name=='Boardwalk':
            for i in range(0,N,64):
                d.rectangle((0,i,N,i+3),(70,43,30))
                for j in range(25,N,512):
                    d.ellipse((j,i+15,j+5,i+20),(52,38,32))
    if name=='PackedEarth':
        grain -= 14*(np.cos(x*pi/256)>.94)
    if name=='Canvas':
        grain += 3*np.sin(x*pi/2)+3*np.cos(y*pi/2)
        for i in range(0,N,256):
            d.rectangle((i,0,i+36,N),(250,204,131))
            d.rectangle((i+48,0,i+54,N),(250,204,131))
    if name=='Flagstone':
        for i in range(0,N,128):
            for j in range(0,N,128):
                d.rectangle((i,j,i+127,j+127),outline=(165,124,90),width=2)
                d.polygon([(i-14,j),(i,j-14),(i+14,j),(i,j+14)],(147,77,46))
    if name in ('Zellij','Stucco'):
        glazed = name=='Zellij'
        rough = 71 if glazed else 181
        for i in range(-128,N+128,128):
            for j in range(-128,N+128,128):
                def star(r,s):
                    return [(i+cos(t*pi/8)*(s if t%2 else r),j+sin(t*pi/8)*(s if t%2 else r)) for t in range(16)]
                for r,s,c in [(90,45,(241,223,176)),(79,39,(21,56,80)),(59,28,(44,163,146)),(36,17,(250,205,114))]:
                    d.polygon(star(r,s),c if glazed else ((200,157,104) if r in (79,36) else color))
    if name=='Water':
        grain = noise(42,190)*5+noise(93,240)*2
        rough = 28
    if name=='Canvas':
        for i in [0]:
            d.rectangle((0,i,N,i+511),(21,54,62))
            d.rectangle((32,i+25,N-32,i+487),outline=(244,158,54),width=13)
            d.rectangle((65,i+55,N-65,i+457),outline=(235,212,153),width=5)
            letters = [['011030414536160501'],['06003041423303','2346'],['06003041423303','3344453606'],['0040','2026','0646'],['0040','2026'],['060200304146','0343'],['000646']]
            for k,paths in enumerate(letters):
                for path in paths:
                    d.line([(203+k*244+int(u)*45,i+126+int(v)*43) for u,v in zip(path[::2],path[1::2])],fill=(254,218,142),width=30,joint='curve')
    rgb = np.asarray(a,dtype='f')+grain[:,:,None]
    height = grain*.012+np.asarray(a,dtype='f').mean(2)*.004
    if name=='Water': height=grain*.02
    normal = np.stack([np.roll(height,1,1)-np.roll(height,-1,1),np.roll(height,-1,0)-np.roll(height,1,0),np.ones_like(height)],2)
    normal /= np.linalg.norm(normal,axis=2,keepdims=True)
    orm = np.empty_like(rgb)
    orm[:]=(255,rough,0)
    (root/name).mkdir(exist_ok=True)
    for suffix,data in [('colour',rgb),('n',127.5+normal*127.5),('orm',orm)]:
        Image.fromarray(np.clip(data,0,255).astype('uint8')).save(root/name/f'{name}_{suffix}.png',compress_level=2)
