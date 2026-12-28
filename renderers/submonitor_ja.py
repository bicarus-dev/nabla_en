from PIL import Image, ImageDraw, ImageFilter, ImageFont

white = (255, 255, 255)
dark = (23, 23, 23)
font = ImageFont.truetype('seguisb.ttf', 100)
bold = ImageFont.truetype('segoeuib.ttf', 100)
regular = ImageFont.truetype('segoeui.ttf', 100)


def label(image, text, box, face=font, color=white, outline=None):
    x, y, w, h = box
    mask = Image.new('L', (int(face.getlength(text)) + 24, 160))
    ImageDraw.Draw(mask).text((10, 0), text, font=face, fill=255)
    mask = mask.crop(mask.getbbox())
    if face == font and mask.height < 85 and h >= 16:
        y += 1
        h -= 2

    natural_width = mask.width * h / mask.height
    width = min(w, round(natural_width))
    if width < natural_width * 0.6:
        raise ValueError(f'Text too long: {text}')
    left = x + (w - width) // 2
    if outline:
        rim = Image.new('L', (width * 4 + 16, h * 4 + 16))
        rim.paste(mask.resize((width * 4, h * 4)), (8, 8))
        rim = rim.filter(ImageFilter.MaxFilter(15)).resize((width + 4, h + 4))
        image.paste((*outline, 255), (left - 2, y - 2), rim)
    mask = mask.resize((width, h), Image.Resampling.LANCZOS)
    image.paste((*color, 255), (left, y), mask)


def button(image, text, originals):
    # the Results button has the shortest caption. Restore the stripe and
    # circular trim beneath it using unobstructed parts of the same artwork.
    base = Image.open(originals / 'icon_result.png')
    for y in range(30, 62):
        for x in range(91, 196):
            if x < 119:
                pixel = base.getpixel((x + round((y - 28) * 0.55), 28))
            elif x < 187:
                pixel = base.getpixel((150, 28))
            else:
                pixel = base.getpixel((418 - x, y))
            base.putpixel((x, y), pixel)

    if image.filename.endswith('icon_achive.png'):
        with Image.open(originals / 'icon_option.png') as option:
            image.paste(option.crop((71, 30, 76, 62)), (71, 30))
    image.paste(base.crop((76, 30, 226, 62)), (76, 30))
    label(image, text, (78, 35, 144, 22), bold, outline=(0, 0, 0))
    return image


def render(source, text):
    name = source.stem
    original = Image.open(source)
    if name == 'text_viewer_non':
        original.paste(original.getpixel((8, 8)), (4, 4, original.width - 4, original.height - 4))
        label(original, text, (12, 22, original.width - 24, 28), regular)
        return original
    if name.startswith('icon_'):
        return button(original, text, source.parent)

    image = Image.new('RGBA', original.size, (*white, 0))
    w, h = image.size
    if name == 'early_late_color':
        image.paste(original.crop((0, 0, 78, h)), (0, 0))
        label(image, text.removeprefix('/ '), (129, 3, 91, 15))
    elif name == 'challengeoption':
        title, subtitle = text.split('|')
        label(image, title, (3, 1, 188, 18))
        label(image, subtitle, (3, 21, 188, 13))
    elif name in ('graphs_timing', 'hi_speed', 'sound_timing'):
        label(image, text, (3, 2, w - 6, 18), bold, outline=(15, 15, 21))
    elif name in ('home_option', 'search_music'):
        label(image, text, (2, 1, w - 4, 29), regular, dark)
    else:
        _, top, _, bottom = original.getbbox()
        height = min(bottom - top, 20) - 1
        if name == 'tenkey_return':
            height = 21
        if name in ('critical', 'near'):
            height = 14
        label(image, text, (2, (top + bottom - height) // 2, w - 4, height))
    return image
