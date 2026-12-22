"""Render the iridescent satellites for the site background: knotted light.

Draws soft, thick translucent tubes around the curves that knotted light fields
follow, each from one view angle, as a strip of transparent sprites that
index.html sets orbiting the mark, each tagged with its form and view angle:

  T(2,3)  trefoil torus knot
  4_1     figure-eight knot
  T(2,5)  cinquefoil torus knot
  HOPF    linked fibers of the Hopf fibration (a Hopfion)

Color follows how squarely the surface faces the viewer: face-on reads pale
lavender, turning edges run through violet, blue, cyan, green and gold (a
thin-film look). Samples add together, so overlapping folds glow, and the sum
is softened, tone-mapped and stored as color plus alpha. Writes
brand-assets/satellites.webp.

Usage:
    python brand-assets/render-field.py            # satellites strip
    python brand-assets/render-field.py --tile     # preview on the ground in exports/
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageFilter

OUT = Path(__file__).resolve().parent / "satellites.webp"
GROUND = np.array([5, 5, 7], dtype=np.float32) / 255.0

# facing (|n . view|) -> color; 0 = grazing edge, 1 = face-on
PALETTE = [
    (0.00, "#FF5A3A"),
    (0.12, "#FFD24A"),
    (0.24, "#6FF08A"),
    (0.38, "#3FD2F5"),
    (0.54, "#6F6BFF"),
    (0.74, "#B08AFF"),
    (1.00, "#E2D2FF"),
]


def hex_rgb(h: str) -> np.ndarray:
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], dtype=np.float32) / 255.0


STOPS = np.array([p for p, _ in PALETTE], dtype=np.float32)
COLORS = np.stack([hex_rgb(c) for _, c in PALETTE])


def palette(f: np.ndarray) -> np.ndarray:
    return np.stack([np.interp(f, STOPS, COLORS[:, k]) for k in range(3)], axis=-1)


BODY = hex_rgb("#C9B2FF")


def hsv(h: np.ndarray, sat: float, val: float) -> np.ndarray:
    """Vectorized HSV -> RGB, h in turns."""
    k = (np.array([5.0, 3.0, 1.0])[None, :] + h[:, None] * 6.0) % 6.0
    return val - val * sat * np.clip(np.minimum(k, 4.0 - k), 0, 1)


def thin_film(f: np.ndarray) -> np.ndarray:
    """Thin-film look: as the surface turns away the hue sweeps through the
    spectrum one and a half times (violet, magenta, orange, gold, green, cyan),
    laid over a pale lavender body."""
    g = (1.0 - f) ** 0.9
    rainbow = hsv(0.78 - 1.35 * g, 0.9, 1.0)
    m = np.clip(g * 1.5, 0, 1)[:, None]
    return BODY * (1 - m) + rainbow * m


Curve = Callable[[np.ndarray], np.ndarray]
Shape = tuple[np.ndarray, np.ndarray]


def tube(curve: Curve, rho: float, nt: int = 1100, ns: int = 120) -> Shape:
    """Points and unit normals of a tube of radius rho around a closed curve on [0, 2pi)."""
    t = np.linspace(0, 2 * np.pi, nt, endpoint=False)
    c = curve(t)
    tan = np.roll(c, -1, axis=0) - np.roll(c, 1, axis=0)
    tan /= np.linalg.norm(tan, axis=-1, keepdims=True)
    frames = np.empty_like(tan)                          # parallel-transported frame: no twist
    n = np.cross(tan[0], [0.3, 0.5, 0.8])
    for i in range(nt):
        n = n - tan[i] * (n @ tan[i])
        n /= np.linalg.norm(n)
        frames[i] = n
    b = np.cross(tan, frames)
    s = np.linspace(0, 2 * np.pi, ns, endpoint=False)
    nrm = np.cos(s)[None, :, None] * frames[:, None] + np.sin(s)[None, :, None] * b[:, None]
    pts = c[:, None] + rho * nrm
    return pts.reshape(-1, 3), nrm.reshape(-1, 3)


def torus_knot(p: int, q: int, R: float = 2.0, r: float = 0.9) -> Curve:
    def c(t: np.ndarray) -> np.ndarray:
        a = R + r * np.cos(q * t)
        return np.stack([a * np.cos(p * t), a * np.sin(p * t), r * np.sin(q * t)], axis=-1)
    return c


def figure_eight(t: np.ndarray) -> np.ndarray:
    return np.stack([(2 + np.cos(2 * t)) * np.cos(3 * t),
                     (2 + np.cos(2 * t)) * np.sin(3 * t),
                     np.sin(4 * t)], axis=-1)


def hopf_fiber(eta: float, phi: float) -> Curve:
    """Fiber over one point of S^2, stereographically projected from S^3 to R^3."""
    def c(t: np.ndarray) -> np.ndarray:
        z1 = np.cos(eta / 2) * np.exp(1j * t)
        z2 = np.sin(eta / 2) * np.exp(1j * (t + phi))
        return np.stack([z1.real, z1.imag, z2.real], axis=-1) / (1 - z2.imag)[:, None]
    return c


def hopf() -> Shape:
    parts = [tube(hopf_fiber(np.pi / 2.6, k * np.pi / 2), 0.2, nt=700, ns=90) for k in range(4)]
    return np.concatenate([p for p, _ in parts]), np.concatenate([n for _, n in parts])


SHAPES: dict[str, Callable[[], Shape]] = {
    "T(2,3)": lambda: tube(torus_knot(2, 3), 0.62),
    "4_1": lambda: tube(figure_eight, 0.55),
    "T(2,5)": lambda: tube(torus_knot(2, 5, 2.1, 0.8), 0.42),
    "HOPF": hopf,
}


def rot(theta_deg: float, phi_deg: float) -> np.ndarray:
    t, p = np.radians(theta_deg), np.radians(phi_deg)
    rx = np.array([[1, 0, 0], [0, np.cos(t), -np.sin(t)], [0, np.sin(t), np.cos(t)]])
    ry = np.array([[np.cos(p), 0, np.sin(p)], [0, 1, 0], [-np.sin(p), 0, np.cos(p)]])
    return rx @ ry


def render(shape: Shape, theta: float, phi: float, size: int) -> np.ndarray:
    """Light only (no ground), RGB in 0..1: the glow of one view of one form."""
    pts, nrm = shape
    pts = pts - pts.mean(axis=0)
    pts = pts / np.linalg.norm(pts, axis=-1).max()
    R = rot(theta, phi)
    p = pts @ R.T
    facing = np.abs((nrm @ R.T)[:, 2])
    col = thin_film(facing)
    weight = 0.75 + 0.7 * (1.0 - facing) ** 2          # soft body, gently brighter rims
    scale = size * 0.36
    x = (p[:, 0] * scale + size / 2).astype(int)
    y = (-p[:, 1] * scale + size / 2).astype(int)
    ok = (x >= 0) & (x < size) & (y >= 0) & (y < size)
    # translucent glow: every layer adds
    acc = np.zeros((size, size, 3), dtype=np.float32)
    for k in range(3):
        np.add.at(acc[:, :, k], (y[ok], x[ok]), (col[ok, k] * weight[ok]).astype(np.float32))
    acc /= np.percentile(acc[acc > 0], 99.5) + 1e-9
    img = Image.fromarray(np.clip(acc * 120, 0, 255).astype(np.uint8))
    sharp = np.asarray(img.filter(ImageFilter.GaussianBlur(size / 160)), dtype=np.float32) / 120.0
    halo = np.asarray(img.filter(ImageFilter.GaussianBlur(size / 28)), dtype=np.float32) / 120.0
    glow = 1.0 - np.exp(-1.1 * (sharp + 0.45 * halo))   # marshmallow glow around the form
    glow = glow.mean(axis=-1, keepdims=True) * np.array([0.86, 0.8, 1.0])   # lavender, no hue mixing

    # clean bands: the hue of the front-most surface only
    order = np.argsort(p[ok, 2])                        # far to near; nearest written last
    yy, xx, cc = y[ok][order], x[ok][order], col[ok][order]
    front = np.zeros((size, size, 3), dtype=np.float32)
    front[yy, xx] = cc
    cov = np.zeros((size, size), dtype=np.float32)
    cov[yy, xx] = 1.0
    blur = ImageFilter.GaussianBlur(size / 130)
    fb = np.stack([np.asarray(Image.fromarray((front[:, :, k] * 255).astype(np.uint8)).filter(blur),
                              dtype=np.float32) / 255.0 for k in range(3)], axis=-1)
    cb = np.asarray(Image.fromarray((cov * 255).astype(np.uint8)).filter(blur), dtype=np.float32)[..., None] / 255.0
    surface = fb / np.maximum(cb, 1e-3) * cb ** 1.2

    lit = np.clip(0.5 * surface + 0.62 * glow, 0, 1)
    mean = lit.mean(axis=-1, keepdims=True)
    return np.clip(mean + (lit - mean) * 1.25, 0, 1)


def to_rgba(lit: np.ndarray) -> np.ndarray:
    """Unpremultiply light into color + alpha, so a sprite glows over any ground."""
    a = lit.max(axis=-1, keepdims=True)
    rgb = np.where(a > 1e-4, lit / np.maximum(a, 1e-4), 0)
    return np.concatenate([rgb, a], axis=-1)


# The satellites: one strip, one frame per (form, theta, phi); index.html places each frame.
SATELLITES = [
    ("T(2,3)", 45, 0), ("HOPF", -45, 180), ("4_1", 0, 90), ("T(2,5)", 45, 225),
    ("T(2,3)", -45, 135), ("HOPF", 0, 45), ("4_1", 45, 270), ("T(2,5)", 0, 0),
    ("HOPF", 90, 0), ("T(2,3)", 0, 315),
]


def main() -> None:
    built = {k: f() for k, f in SHAPES.items()}
    size = 256
    frames = [to_rgba(render(built[n], t, p, size)) for n, t, p in SATELLITES]
    strip = np.concatenate(frames, axis=1)
    img = Image.fromarray((np.clip(strip, 0, 1) * 255).astype(np.uint8), "RGBA")
    if "--tile" in sys.argv:
        out = OUT.parent / "exports" / "field-test.png"
        out.parent.mkdir(exist_ok=True)
        Image.alpha_composite(Image.new("RGBA", img.size, (5, 5, 7, 255)), img).save(out)
        print(out)
        return
    img.save(OUT, "WEBP", quality=86, method=6)
    print(OUT, img.size, f"{OUT.stat().st_size // 1024} KB")
    for i, (n, t, p) in enumerate(SATELLITES):
        print(i, f"{n}  {p}\u00b0, {t}\u00b0")


if __name__ == "__main__":
    main()
