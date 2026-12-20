"""Original seamless surfaces. Run with Python 3, NumPy and Pillow."""
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SIZE = 2048
rng = np.random.default_rng(420)
for name, colour, rough, metal, grain in [
    ("Panel", (233, 234, 232), 135, 0, 1),
    ("Trim", (161, 166, 170), 82, 235, 4),
    ("Glass", (34, 68, 82), 28, 0, 0),
    ("Concrete", (160, 158, 153), 196, 0, 7),
]:
    folder = ROOT / "Materials" / name
    folder.mkdir(exist_ok=True)
    def save(kind, pixels):
        Image.fromarray(np.clip(pixels, 0, 255).round().astype('uint8')).save(
            folder / f"{name}_{kind}.png")

    noise = rng.normal(size=(SIZE, SIZE)).astype('f')
    if name == "Trim":
        noise = sum(np.roll(noise, i, axis=1) for i in range(16)) / 4
    if name == "Concrete":
        for scale in (8, 64, 256):
            grid = rng.normal(size=(scale, scale)).astype('f')
            pad = SIZE // scale
            noise += np.asarray(Image.fromarray(np.pad(grid, 1, mode='wrap')).resize(
                (SIZE + 2*pad,) * 2, Image.Resampling.BICUBIC))[pad:-pad, pad:-pad] * .52
    noise *= grain
    save("colour", colour + noise[..., None])
    save("orm", np.stack((np.full_like(noise, 255), rough + noise,
                          np.full_like(noise, metal)), -1))
    dx, dy = [(np.roll(noise, 1, axis=i) - np.roll(noise, -1, axis=i)) * .45
              for i in (1, 0)]
    normal = np.stack((dx, -dy, np.full_like(dx, 127)), -1)
    save("n", 127.5 + 127.5 * normal / np.linalg.norm(normal, axis=-1, keepdims=True))
