from PIL import Image, ImageFilter

from .mode_credit_ja import label


def title(size, name, parts, *, width=156, height=188):
    # align the full-width effects with the four individual letter tiles.
    w, h = size
    count = 1 if w == 206 else 4
    if len(parts) != count:
        raise ValueError(f'{name}: expected {count} segments')
    red = name.endswith('_red') or 'glitch' in name
    image = Image.new('RGBA', size)
    for i, letter in enumerate(parts):
        x = round((i + 0.5) * w / count)
        label(image, letter, x, h // 2, width, height, 'timesbd', stroke=0)

    mask = image.getchannel('A')
    halo = Image.new('RGBA', size, '#ff978a' if red else '#9befff')
    halo.putalpha(mask.filter(ImageFilter.GaussianBlur(26)))
    if 'blur' in name:
        # horizontal motion blur with narrow highlights across the strokes
        streaks = mask.resize((w // 42, h)).resize(size)
        for y in (53, 92, 121, 157):
            streaks.paste(mask.crop((0, y, w, y + 4)), (0, y))
        image = Image.new('RGBA', size, 'white')
        image.putalpha(streaks)
    halo.alpha_composite(image)
    if 'glitch' in name:
        bands = [(56, 18, -22), (94, 10, 28), (131, 23, -14), (162, 6, 18)]
        if name.endswith('2'):
            bands = [(44, 11, 16), (79, 21, -30), (116, 9, 23), (149, 14, -22)]
        for y, height, shift in bands:
            strip = halo.crop((-shift, y, w - shift, y + height))
            halo.paste(strip, (0, y))
    return halo


def render(source, text):
    name = source.stem
    with Image.open(source) as original:
        image = original.copy()

    if name == 'tex_total_chievement':
        image = Image.new('RGBA', image.size)
        label(image, text, 57, 19, 110, 47, 'timesbd', stroke=0)
    elif name in ('tex_total_fail', 'tex_total_success'):
        ink = '#e38781' if name == 'tex_total_fail' else '#ffdeae'
        caption = Image.new('RGBA', (324, 66))
        label(caption, text, 161, 33, 312, 69, 'timesbd', ink, 0, glow=ink)
        image.paste(caption, (242, 10))
    elif name == 'tex_win_ticket_bpl':
        earned, total, unit = text.split('|')
        # leave the two number slots and the character artwork untouched.
        image.paste(image.crop((423, 31, 424, 60)).resize((88, 29)), (426, 31))
        image.paste(image.crop((379, 70, 380, 99)).resize((108, 29)), (269, 70))
        image.paste(image.crop((480, 70, 481, 99)).resize((29, 29)), (484, 70))
        label(image, earned, 470, 46, 86, size=23, stroke=1.5)
        label(image, total, 323, 84, 104, size=24, stroke=1.5)
        label(image, unit, 499, 84, 29, size=19, stroke=1.5)
    elif name.startswith('text_syoji'):
        end = 133 if name == 'text_syojiap' else 145
        image.paste((0, 0, 0, 0), (71, 0, end, 30))
        label(image, text, 71, 16, end - 71, 16, 'seguisb', stroke=0, left=True)
    else:
        return title(image.size, name, text)
    return image
