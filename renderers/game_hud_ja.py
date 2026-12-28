from PIL import Image

from .mode_credit_ja import label


def render(source, text):
    with Image.open(source) as original:
        image = original.copy()

    crash, crash_end, retry, retry_end, hold, auto, auto_end, toggle = text.split('|')
    panels = ((crash, crash_end), (retry, retry_end), (auto, auto_end, toggle))
    konaste = source.stem == 'pt_sousa_ks'

    # sample each panel's clean margin to retain the background gradient.
    for i, lines in enumerate(panels):
        left = 32 + 356 * i if konaste else 32 + 353 * i
        y = 43 if konaste else (53 if i == 2 else 57)
        top = y - 9
        bottom = y + 19 * (len(lines) - 1) + 9
        stripe = image.crop((left - 4, top, left - 3, bottom))
        image.paste(stripe.resize((312, bottom - top)), (left, top))
        x = left + 3 if konaste else left + 156
        for j, line in enumerate(lines):
            label(image, line, x, y + 19 * j, 308, 16, 'seguisb', stroke=0, left=konaste)

    if konaste:
        # the first diagram has the same buttons without the overlaid caption.
        image.paste(image.crop((152, 102, 205, 122)), (515, 102))
        label(image, hold, 541, 112, 51, size=16, stroke=2, glow='#68e9ed')
    else:
        stripe = image.crop((635, 111, 636, 131))
        image.paste(stripe.resize((50, 20)), (573, 111))
        label(image, hold, 597, 121, 48, size=15, stroke=0)
    return image
