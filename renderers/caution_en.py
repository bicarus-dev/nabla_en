from PIL import Image

from .mode_credit_ja import label


def render(source, text):
    with Image.open(source) as original:
        image = original.copy()

    # keep the warning symbols on both sides of the message.
    image.paste((0, 0, 0, 0), (100, 0, 882, 38))
    label(image, text, 491, 19, 776, 25, 'seguisb', '#f8d9b5', 2, (249, 157, 52, 128))
    return image
