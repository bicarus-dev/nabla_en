from PIL import Image, ImageDraw, ImageFilter, ImageFont

from .mode_credit_ja import label


def announcement(size, text, gold):
    # match the metallic fill and soft halo on the announcement tiles.
    w, h = size
    font = ImageFont.truetype('timesbd.ttf', 400)
    bounds = font.getbbox(text)
    mask = Image.new('L', (bounds[2] - bounds[0], bounds[3] - bounds[1]))
    ImageDraw.Draw(mask).text((-bounds[0], -bounds[1]), text, font=font, fill=255)
    height = 100 if w == 202 else 92
    width = min(w - 56, round(mask.width * height / mask.height))
    if width < mask.width * height / mask.height * 0.6:
        raise ValueError(f'Title too long: {text}')
    mask = mask.resize((width, height), Image.Resampling.LANCZOS)
    position = ((w - width) // 2, (h - height) // 2)
    alpha = Image.new('L', size)
    alpha.paste(mask, position)

    colors = ('#dfb178', '#fff7cd', '#d9bb71') if gold else ('#b6c8d7', '#f5f5f5', '#a8bbce')
    image = Image.new('RGBA', size, colors[0])
    image.putalpha(alpha.filter(ImageFilter.GaussianBlur(17)))
    edge = '#563817' if gold else '#182f47'
    image.paste(edge, mask=alpha.filter(ImageFilter.MaxFilter(5)))
    gradient = Image.new('RGBA', (1, 3))
    for y, color in enumerate(colors):
        gradient.paste(color, (0, y, 1, y + 1))
    image.paste(gradient.resize(mask.size), position, mask)
    return image


def render(source, text):
    name = source.stem
    with Image.open(source) as original:
        image = original.copy()

    if name.startswith('txt_title_') or image.size == (202, 202):
        return announcement(image.size, text, name == 'txt_title_final')

    if name.startswith('box_update_'):
        image.paste(image.getpixel((20, 10)), (14, 6, 203, 27))
        ink = '#052c31' if name == 'box_update_store' else '#311b05'
        label(image, text, 108, 16, 184, 17, 'seguisb', ink, 0)
    elif name == 'pt_box':
        first, second = text.split('|')
        image.paste((0, 0, 0, 204), (5, 54, 197, 87))
        label(image, first, 101, 64, 192, size=15, stroke=0)
        label(image, second, 101, 80, 192, size=15, stroke=0)
    elif name == 'pt_retry':
        first, second, hold = text.split('|')
        image.paste((0, 0, 0, 255), (60, 46, 292, 88))
        image.paste(image.crop((275, 109, 276, 132)).resize((54, 23)), (207, 109))
        label(image, first, 176, 57, 310, size=17, stroke=0)
        label(image, second, 176, 76, 310, size=17, stroke=0)
        label(image, hold, 232, 121, 54, size=16, stroke=0)
    elif name == 'result_box_pcb':
        image.paste(image.crop((114, 5, 115, 26)).resize((94, 21)), (16, 5))
        label(image, text, 20, 15, 85, 16, 'seguisb', stroke=0, left=True)
    elif name == 'text_switch_result_type':
        image.paste((0, 0, 0, 0), (240, 0, 514, 106))
        label(image, text, 248, 53, 200, size=20, stroke=2, left=True)
    elif name == 'text_update':
        image.paste((0, 0, 0, 0), (320, 0, 534, 30))
        label(image, text, 326, 15, 120, 20, 'seguisb', stroke=0, left=True)
    elif name == 'text_update_rival':
        # leave space for the rival name and score drawn by the game.
        prefix, suffix = text.split('|')
        image.paste((0, 0, 0, 0), (159, 0, 237, 30))
        image.paste((0, 0, 0, 0), (373, 0, 534, 30))
        label(image, prefix, 159, 15, 78, 20, 'seguisb', stroke=0, left=True)
        label(image, suffix, 373, 15, 120, 20, 'seguisb', stroke=0, left=True)
    else:
        raise ValueError(f'Unknown result texture: {name}')
    return image
