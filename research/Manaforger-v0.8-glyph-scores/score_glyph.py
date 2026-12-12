"""Ink + white-space glyph score (draft for creator approval).
Score = 100 * sqrt(Ink * Space)
  Ink   = Jaccard overlap of the two stroke maps (both redrawn at one pen width)
  Space = mean over the glyph frame of exp(-|DA-DB| / TAU), where D is each glyph's distance-to-nearest-stroke map
          (a pixel counts fully only if it sits the same distance from ink in both glyphs)
"""
import io, sys, re
import numpy as np, cairosvg
from PIL import Image
from scipy.ndimage import distance_transform_edt, binary_dilation
from skimage.morphology import skeletonize, disk

S = 256          # comparison frame (pixels)
MARGIN = 0.08    # empty border around the glyph's bounding box
PEN = 3          # common pen radius in pixels after re-drawing
TAU = 5          # white-space tolerance in pixels (about 2% of glyph width)

def raster(svg_text, size=768):
    png = cairosvg.svg2png(bytestring=svg_text.encode(), output_width=size, output_height=size, background_color="white")
    a = np.asarray(Image.open(io.BytesIO(png)).convert("L"))
    return a < 128

def normalise(ink):
    """Crop to ink, keep aspect, centre in a fixed frame: position and scale are not scored, shape is."""
    ys, xs = np.nonzero(ink)
    crop = ink[ys.min():ys.max()+1, xs.min():xs.max()+1]
    h, w = crop.shape; side = max(h, w)
    box = np.zeros((side, side), bool)
    box[(side-h)//2:(side-h)//2+h, (side-w)//2:(side-w)//2+w] = crop
    inner = int(S * (1 - 2*MARGIN))
    im = Image.fromarray(box.astype(np.uint8)*255).resize((inner, inner), Image.BILINEAR)
    out = np.zeros((S, S), bool); o = (S-inner)//2
    out[o:o+inner, o:o+inner] = np.asarray(im) > 127
    return out

def prepare(svg_text):
    ink = normalise(raster(svg_text))
    skel = skeletonize(ink)                       # pen thickness removed ...
    strokes = binary_dilation(skel, disk(PEN))    # ... and redrawn at one common width
    dist = distance_transform_edt(~skel)          # white-space map: distance to nearest stroke
    return strokes, dist

def score(a, b):
    (sa, da), (sb, db) = a, b
    ink = (sa & sb).sum() / max((sa | sb).sum(), 1)
    m = int(S*MARGIN)
    space = np.exp(-np.abs(da - db)[m:-m, m:-m] / TAU).mean()
    return 100*np.sqrt(ink*space), ink, space
