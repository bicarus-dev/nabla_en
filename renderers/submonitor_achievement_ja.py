from math import hypot

from PIL import Image

from .submonitor_ja import bold, label, white


def render(source, text):
    with Image.open(source) as original:
        image = original.copy()

    if source.stem == 'font_change_achieve':
        image = Image.new('RGBA', image.size)
        box = (63, 33, 120, 18)
        color = white
    elif source.stem == 'font_getall':
        # sample the unobstructed outer arc to continue each ring under the text.
        for y in range(30, 54):
            for x in range(30, 172):
                radius = round(hypot(x - (42 if x < 101 else 159), y - 41))
                if radius < 14:
                    pixel = image.getpixel((42 if x < 101 else 159, 29))
                elif radius < 29:
                    pixel = image.getpixel((42 - radius if x < 101 else 159 + radius, 41))
                elif 70 <= x <= 100:
                    pixel = image.getpixel((x + round((y - 29) * 0.55), 29))
                else:
                    pixel = (0, 0, 0, 255)
                image.putpixel((x, y), pixel)
        box = (35, 33, 132, 18)
        color = white
    else:
        color = {
            'button_list_finish': (79, 79, 79),
            'button_list_get': white,
            'button_list_notyet': (127, 127, 127),
        }[source.stem]
        image.paste((0, 0, 0, 255), (38, 15, 144, 39))
        for y in range(15, 39):
            offset = round((y - 14) * 0.55)
            image.paste(image.crop((43 + offset, 14, 78 + offset, 15)), (43, y))
        box = (39, 18, 104, 18)

    label(image, text, box, bold, color, outline=(0, 0, 0))
    return image
