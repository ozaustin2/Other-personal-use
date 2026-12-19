"""
Preview renderer: OpenSCAD (OpenCSG preview keeps colours) + PIL backdrop.

    python3 render.py <render_dir> <out.png> eye=x,y,z center=x,y,z [size=W,H]
                      [hide=substr,...] [only=substr,...] [explode=SA:dx,dy,dz;...]
"""
import json
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import COL  # noqa


def render(rdir, out, eye, center, size=(1800, 1350), hide=(), only=(), explode=None, extra_scad=""):
    rdir = os.path.abspath(rdir)
    parts = json.load(open(os.path.join(rdir, "parts.json")))
    lines = []
    for name, d in parts.items():
        if any(h in name for h in hide):
            continue
        if only and not any(o in name for o in only):
            continue
        c = COL[d["color"]]
        off = (0, 0, 0)
        if explode and d["sa"] in explode:
            off = explode[d["sa"]]
        lines.append(f'translate([{off[0]},{off[1]},{off[2]}]) color([{c[0]},{c[1]},{c[2]}]) '
                     f'import("{os.path.join(rdir, name + ".stl")}", convexity=6);')
    scad = os.path.join(rdir, "_scene_" + os.path.splitext(os.path.basename(out))[0] + ".scad")
    open(scad, "w").write("\n".join(lines) + "\n" + extra_scad)
    cam = ",".join(str(v) for v in (*eye, *center))
    tmp = out + ".raw.png"
    subprocess.run(["xvfb-run", "-a", "openscad", "-o", tmp, f"--imgsize={size[0]},{size[1]}",
                    f"--camera={cam}", "--colorscheme=Tomorrow", "--projection=p", scad],
                   check=True, capture_output=True)
    im = np.asarray(Image.open(tmp).convert("RGB")).astype(float)
    bg = im[2, 2].copy()
    mask = (np.abs(im - bg).sum(axis=2) < 3).astype(float)
    mask_img = Image.fromarray((mask * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8))
    mask = np.asarray(mask_img).astype(float)[..., None] / 255.0
    h, w = im.shape[:2]
    yy = np.linspace(0, 1, h)[:, None, None]
    xx = np.linspace(-1, 1, w)[None, :, None]
    top = np.array([92, 86, 80], float)
    bot = np.array([46, 44, 44], float)
    grad = top * (1 - yy) + bot * yy
    vign = 1 - 0.25 * (xx ** 2)
    backdrop = grad * vign
    outim = im * (1 - mask) + backdrop * mask
    Image.fromarray(np.clip(outim, 0, 255).astype(np.uint8)).save(out)
    os.remove(tmp)
    return out


def _parse(argv):
    kw = {}
    rdir, out = argv[1], argv[2]
    for a in argv[3:]:
        k, v = a.split("=", 1)
        if k in ("eye", "center"):
            kw[k] = tuple(float(x) for x in v.split(","))
        elif k == "size":
            kw[k] = tuple(int(x) for x in v.split(","))
        elif k in ("hide", "only"):
            kw[k] = tuple(v.split(","))
        elif k == "explode":
            ex = {}
            for item in v.split(";"):
                sa, vec = item.split(":")
                ex[sa] = tuple(float(x) for x in vec.split(","))
            kw[k] = ex
    return rdir, out, kw


if __name__ == "__main__":
    rdir, out, kw = _parse(sys.argv)
    render(rdir, out, **kw)
    print(out)
