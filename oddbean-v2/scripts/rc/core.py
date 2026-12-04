"""Small shared helpers: seeded random numbers, colours, easing, constants."""
import colorsys
import math
from pathlib import Path

FPS = 30
INK = "#16121a"
ROOT = Path(__file__).resolve().parents[2]          # the skill folder
FONTS = ROOT / "assets" / "fonts"


# ---------------------------------------------------------------- random
class Rand:
    """Deterministic random numbers (mulberry32), callable like the original rand()."""

    def __init__(self, seed=1):
        self.s = (int(seed) * 2654435761 + 0x6D2B79F5) & 0xFFFFFFFF

    def __call__(self):
        self.s = (self.s + 0x6D2B79F5) & 0xFFFFFFFF
        t = self.s
        t = ((t ^ (t >> 15)) * (t | 1)) & 0xFFFFFFFF
        t ^= (t + (((t ^ (t >> 7)) * (t | 61)) & 0xFFFFFFFF)) & 0xFFFFFFFF
        return ((t ^ (t >> 14)) & 0xFFFFFFFF) / 4294967296.0

    def fork(self, k=1):
        return Rand((self.s ^ (int(k) * 0x9E3779B1)) & 0xFFFFFFFF)

    def range(self, a, b):
        return a + (b - a) * self()

    def int(self, a, b):
        return int(math.floor(self.range(a, b + 1 - 1e-9)))

    def pick(self, seq):
        return seq[int(self() * len(seq)) % len(seq)]

    def chance(self, p):
        return self() < p


# ---------------------------------------------------------------- colours
def rgb(c):
    """'#rrggbb' | (r,g,b) 0-255 | (r,g,b) 0-1 floats -> (r,g,b) ints"""
    if isinstance(c, str):
        c = c.lstrip("#")
        if len(c) == 3:
            c = "".join(ch * 2 for ch in c)
        return (int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16))
    c = tuple(c)
    if all(isinstance(v, float) for v in c[:3]) and max(c[:3]) <= 1.0:
        return tuple(int(round(v * 255)) for v in c[:3])
    return tuple(int(v) for v in c[:3])


def rgba(c, a=255):
    r, g, b = rgb(c)
    return (r, g, b, int(a))


def hexc(c):
    r, g, b = rgb(c)
    return "#%02x%02x%02x" % (max(0, min(255, r)), max(0, min(255, g)), max(0, min(255, b)))


def shade(c, amt):
    """amt > 0 lightens toward white, < 0 darkens toward black (like shadeHex)."""
    r, g, b = rgb(c)
    if amt >= 0:
        f = lambda v: v + (255 - v) * amt
    else:
        f = lambda v: v * (1 + amt)
    return hexc((f(r), f(g), f(b)))


def mix(a, b, t):
    a, b = rgb(a), rgb(b)
    return hexc(tuple(a[i] + (b[i] - a[i]) * t for i in range(3)))


def hsl(h, s, l):
    h = (h % 360) / 360.0
    r, g, b = colorsys.hls_to_rgb(h, max(0, min(1, l)), max(0, min(1, s)))
    return hexc((r * 255, g * 255, b * 255))


def hue_of(c):
    r, g, b = [v / 255 for v in rgb(c)]
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    return h * 360, s, l


def lum(c):
    r, g, b = rgb(c)
    return (0.2126 * r + 0.7152 * g + 0.0722 * b) / 255


# ---------------------------------------------------------------- easing
def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


def smooth(u):
    u = clamp(u)
    return u * u * (3 - 2 * u)


def smoother(u):
    u = clamp(u)
    return u * u * u * (u * (u * 6 - 15) + 10)


def ease_out(u):
    u = clamp(u)
    return 1 - (1 - u) ** 3


def ease_in(u):
    u = clamp(u)
    return u ** 3


def _peak40_table(a=2.2, b=2.8, n=512):
    """CDF of a Beta(a, b) bell whose speed peak sits at 40 % of the move (a-1)/(a+b-2)=0.4:
    soft start (about 0.3 s ramp), peak at 40 %, longer settle. Measured on the reference shorts (references/camera-grammar.md)."""
    xs = [i / n for i in range(n + 1)]
    ys = [0.0]
    for i in range(1, n + 1):
        x = (xs[i] + xs[i - 1]) / 2
        ys.append(ys[-1] + (x ** (a - 1)) * ((1 - x) ** (b - 1)) / n)
    tot = ys[-1]
    return [y / tot for y in ys]


_P40 = _peak40_table()


def peak40(u):
    u = clamp(u)
    x = u * (len(_P40) - 1)
    i = min(int(x), len(_P40) - 2)
    f = x - i
    return _P40[i] * (1 - f) + _P40[i + 1] * f


EASE = {"smooth": smoother, "out": ease_out, "in": ease_in, "linear": clamp, "peak40": peak40}


def lerp(a, b, t):
    return a + (b - a) * t


def lerp3(a, b, t):
    return [a[i] + (b[i] - a[i]) * t for i in range(3)]


def font_path(name="Nunito-Black"):
    p = FONTS / (name if name.endswith(".ttf") else name + ".ttf")
    if p.exists():
        return str(p)
    return str(FONTS / "Nunito-Black.ttf")


# period fonts for signs, by setting (all bundled, SIL OFL / Apache)
SIGN_FONTS = {
    "western": "Rye-Regular", "slab": "AlfaSlabOne-Regular", "ancient": "CinzelDecorative-Bold",
    "medieval": "CinzelDecorative-Bold", "modern": "Montserrat-ExtraBold", "bold": "Bungee-Regular",
    "pirate": "PirataOne-Regular", "japan": "Shojumaru-Regular", "typewriter": "SpecialElite-Regular",
    "round": "Nunito-Black",
}
