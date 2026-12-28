from PIL import Image, ImageFilter

from .mode_credit_ja import label


def large_button(image, source, text):
    # retain the English title above the caption.
    if source.stem == 'icon_crew_l':
        # blend the artwork above and below the old caption.
        top = image.crop((106, 103, 458, 104))
        bottom = image.crop((106, 130, 458, 131))
        mask = image.crop((106, 104, 458, 130)).convert('L').point(lambda v: 255 if v > 200 else 0)
        mask = mask.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(1))
        for y in range(104, 130):
            row = Image.blend(top, bottom, (y - 103) / 27)
            image.paste(row, (106, y), mask.crop((0, y - 104, 352, y - 103)))
    else:
        # restore the circular trim separately from the diagonal stripe.
        if source.stem == 'icon_apiboard_l':
            with Image.open(source.with_name('icon_apica_l.png')) as card:
                image.paste(card.crop((78, 104, 109, 130)), (78, 104))
                image.paste(card.crop((455, 104, 498, 130)), (455, 104))
        for y in range(104, 130):
            row = 172 - y
            image.paste(image.crop((109, row, 143, row + 1)), (109, y))
            image.paste(image.crop((428, row, 455, row + 1)), (428, y))
            shift = round((y - 103) * 0.55)
            image.paste(image.crop((143 + shift, 103, 300 + shift, 104)), (143, y))
            image.paste((0, 0, 0, 250), (300, y, 428, y + 1))
    label(image, text, 286, 117, 416, size=19, stroke=2)


def small_button(image, source, text):
    # the Cancel button has unobstructed end caps shared by the other buttons.
    with Image.open(source.with_name('icon_cancel.png')) as base:
        if image.width == 252:
            image.paste(base.crop((200, 29, 245, 62)), (185, 29))
            left, right = 69, 185
            center, width = 150, 155
        elif source.stem == 'icon_voice':
            image.paste(base.crop((200, 29, 238, 62)), (200, 29))
            left, right = 104, 200
            center, width = 171, 132
        else:
            image.paste(base.crop((47, 29, 73, 62)), (47, 29))
            image.paste(base.crop((200, 29, 228, 62)), (200, 29))
            left, right = 73, 200
            center, width = 136, 178

        # continue the diagonal stripe behind the caption.
        for y in range(29, 62):
            shift = round((y - 28) * 0.55)
            image.paste(image.crop((left + shift, 28, 145 + shift, 29)), (left, y))
            image.paste((0, 0, 0, 255), (145, y, right, y + 1))
    label(image, text, center, 45, width, size=23, stroke=2)


def render(source, text):
    name = source.stem
    with Image.open(source) as original:
        image = original.copy()
    w, h = image.size

    if name.startswith('button_s_'):
        image.paste(image.getpixel((16, 16)), (15, 4, 151, 33))
        ink = '#53542b' if name == 'button_s_kanryou' else '#485927'
        label(image, text, 83, 18, 142, 18, 'seguisb', ink, 0)
    elif name.startswith('font_c_'):
        image.paste((0, 0, 0, 0), (30, 0, w, h))
        label(image, text, 32, 16, 88, size=19, stroke=2, left=True)
    elif name in ('font_misyoji', 'font_sentaku'):
        image = Image.new('RGBA', image.size)
        ink = '#efe67c' if name == 'font_sentaku' else 'white'
        label(image, text, 31, 12, 60, size=17, color=ink, edge=(0, 0, 0, 204))
    elif name in ('font_platebg', 'font_platestyle', 'font_sticker'):
        # extend the original horizontal pinstripes across the lettering.
        image.paste(image.crop((68, 10, 69, 41)).resize((138, 31)), (67, 10))
        label(image, text, 136, 25, 157, size=23, stroke=2)
    elif name == 'icon_tab_filter':
        image.paste((0, 0, 0, 255), (30, 6, 152, 46))
        label(image, text, 91, 25, 148, size=25, stroke=0)
    elif name.endswith('_l'):
        large_button(image, source, text)
    elif name.startswith('icon_') or name == 'font_off':
        small_button(image, source, text)
    elif name == 'font_voicechange':
        image = Image.new('RGBA', image.size)
        label(image, text, w // 2, h // 2, w - 12, size=18, edge=(0, 0, 0, 204))
    else:
        image = Image.new('RGBA', image.size)
        size = 24 if name == 'font_selectcrew' else 20
        label(image, text, w // 2, h // 2, w - 14, size, 'seguisb', '#e5f2f3', 2, (10, 50, 74, 128))
    return image
