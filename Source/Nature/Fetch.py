"""Fetch verified 2K source files to an external cache, never the pack."""
import json
import hashlib
import subprocess
import sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

ASSETS = ['island_tree_01','island_tree_02','island_tree_03','shrub_01','shrub_02',
          'rock_07','rock_09','moon_rock_01']


def fetch(path, url, digest=None):
    if not path.exists() or (digest and hashlib.md5(path.read_bytes()).hexdigest() != digest):
        path.parent.mkdir(parents=True,exist_ok=True)
        subprocess.run(['curl','--retry','2','-fsSL',url,'-o',str(path)],check=True)
    if digest and hashlib.md5(path.read_bytes()).hexdigest() != digest:
        raise ValueError(path)


def download(key):
    page = root / (key+'.html')
    fetch(page,'https://polyhaven.com/a/'+key)
    if 'CC0 1.0 Universal' not in page.read_text():
        raise ValueError('Review licence for '+key)
    source = root / (key+'.json')
    fetch(source,'https://api.polyhaven.com/files/'+key)
    data = json.loads(source.read_text())
    model = data['gltf']['2k']['gltf']
    files = {key+'.gltf':model, **model['include']}
    for channel in ('Alpha','leaves_alpha'):
        if channel in data:
            files['alpha.png'] = data[channel]['2k']['png']
    for name,info in files.items():
        path = (root/key/name).resolve()
        if root/key not in path.parents or not info['url'].startswith('https://dl.polyhaven.org/'):
            raise ValueError(name)
        fetch(path, info['url'],info['md5'])
    print(key,flush=True)


if __name__ == '__main__':
    root = Path(sys.argv[1]).resolve()
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(download, ASSETS))
