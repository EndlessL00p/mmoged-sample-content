"""Original 4 m tiles for the curved shell kit."""
import numpy as np
from PIL import Image
from pathlib import Path

root = Path(__file__).resolve().parents[2]
rng = np.random.default_rng(192)
y,x = np.mgrid[0:2048,0:2048].astype('f')/512
for name,base,rough,metal in [
        ('Porcelain',(235,232,221),126,8),('Bronze',(70,63,55),91,185),
        ('Panorama',(38,58,63),46,116),('Cedar',(154,106,72),151,0)]:
    folder = root/'Materials'/name
    folder.mkdir(exist_ok=True)
    rgb = np.full((*x.shape,3),base,dtype='f')
    noise = rng.standard_normal(x.shape,dtype='f')
    depth = noise*.5
    if name == 'Porcelain':
        seam = (np.minimum(x%2,2-x%2)<.006)|(np.minimum(y,4-y)<.006)
        rgb[seam] *= .46
        depth[seam] -= 41
    if name == 'Cedar':
        grain = np.sin(y*680+np.sin(x*3+y*24)*4)
        rgb += (grain*8+noise*4+12*np.sin(y*36))[:,:,None]
        rgb[y%.16<.009] *= .36
        depth = grain*2
        depth[y%.16<.009] -= 45
    if name == 'Panorama':
        # Interior shades and ceiling tracks behind the opaque solar coating.
        # The visible upper panes pick up sky. Warm lower panes suggest
        # recessed rooms and shaded timber reveals.
        rgb += ((1-y/4)*33+np.sin(10*x)*3)[:,:,None]
        rgb[y>2.75] *= .72
        rgb[(x>2.43)&(x<3.66)] += (24,8,-3)
        rgb[(y>2.52)&(y<2.57)] *= .55
        blinds = (x<.64)|(x>3.89)
        rgb[blinds] = np.array([89,88,76])+np.sin(82*x[blinds,None])*15
        rgb[y<.16] *= .46
        rgb[(y>.33)&(y<.364)&(x>.68)&(x<2.1)] = (218,182,121)
    def save(suffix,values):
        Image.fromarray(np.clip(values,0,255).astype('uint8')).save(folder/f'{name}_{suffix}.png')
    save('colour',rgb+noise[...,None]*.9)
    mask = np.full(rgb.shape,(255,rough,metal),dtype='f')
    if name == 'Panorama':
        mask[blinds,2] = 60
    save('orm',mask)
    dy,dx = np.gradient(depth)
    norm = np.stack((-dx,dy,np.full_like(dx,127)),-1)
    save('n',127.5+127.5*norm/np.linalg.norm(norm,axis=-1,keepdims=True))
