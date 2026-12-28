from PIL import Image

from .mode_credit_ja import label
from .ver07_panels import extend


def render(source, text):
    im = Image.open(source)
    extend(im, 56, 64, 8, 222, 34)
    ink = '#dbd8d3' if source.stem.endswith('_on') else '#d0d0d0'
    label(im, text, 143, 21, 196, 23, color=ink, stroke=2, edge='#171513')
    return im
