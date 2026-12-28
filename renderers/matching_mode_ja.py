from PIL import Image, ImageFilter

from .mode_credit_ja import label


def banner(size, text, up):
    mask = Image.new('RGBA', size)
    label(mask, text, size[0] // 2, 61, 860, 118, 'arialbi', stroke=0)
    alpha = mask.getchannel('A')
    colors = ('#ff6800', '#ffdc40') if up else ('#505dff', '#28ddff')
    fill = Image.new('RGBA', (1, 2))
    for y, color in enumerate(colors):
        fill.paste(color, (0, y, 1, y + 1))
    gradient = fill.resize(size)
    gradient.putalpha(alpha)
    image = Image.new('RGBA', size)
    image.paste((0, 0, 0, 191), mask=alpha.filter(ImageFilter.MaxFilter(7)))
    image.alpha_composite(gradient)
    return image


def controls(image, lines, change):
    centers = (44, 92, 140, 188) if change else (68, 116, 164)
    if len(lines) != len(centers):
        raise ValueError(f'Expected {len(centers)} control captions')
    for i, (line, y) in enumerate(zip(lines, centers)):
        # the middle rows show a second controller; keep both diagrams intact.
        x = 541 if i in (1, 2) else 418
        stripe = image.crop((910, y - 15, 911, y + 15))
        image.paste(stripe.resize((240, 30)), (x - 2, y - 15))
        label(image, line, x, y, 340, size=21, stroke=2, edge='#242424', left=True)


def render(source, text):
    name = source.stem
    with Image.open(source) as original:
        image = original.copy()
    w, h = image.size
    lines = text.split('|')

    if name.startswith('sel_text_mode_'):
        image.paste((212, 252, 255, 255), (51, 77, 134, 106))
        label(image, text, 92, 91, 90, 21, color='#38646a', stroke=0)
    elif name == 'text_battle_sel':
        image.paste((0, 0, 0, 0), (145, 0, w, h))
        label(image, text, 149, 26, 96, size=20, stroke=2, left=True)
    elif name.startswith('text_explanation_mat'):
        controls(image, lines, '_change' in name)
    elif name.endswith('_search'):
        # keep the original English battle name above the search message.
        image.paste((0, 0, 0, 0), (0, 54, w, h))
        caption = Image.new('RGBA', (w, h - 54))
        label(caption, text, 415, 44, 782, 57, 'arialbi', '#dcffff', 3, '#161624', glow='#ddffff')
        image.paste(caption, (0, 54))
    elif name.startswith('text_chance_') and '_big' in name:
        image = banner(image.size, text, '_up' in name)
        if name.endswith('big2'):
            image = image.convert('RGBa').filter(ImageFilter.GaussianBlur(4)).convert('RGBA')
    elif name.startswith('text_chance_'):
        image = Image.new('RGBA', image.size)
        ink, edge = ('#fdf5bd', '#271c00') if '_up' in name else ('#a9c5ff', '#002146')
        title, subtitle = lines
        label(image, title, 76, 60, 128, 30, 'timesbd', ink, 2, edge)
        label(image, subtitle, 76, 94, 118, 29, 'timesbd', ink, 2, edge)
    elif name in ('text_battle_point', 'text_battle_score'):
        image = Image.new('RGBA', image.size)
        title, rule = lines
        label(image, title, 37, 42, 500, 46, color='#e4f0fb', stroke=3, left=True)
        label(image, rule, 37, 86, 720, size=23, left=True)
    elif name.startswith('text_mode_'):
        image = Image.new('RGBA', image.size)
        label(image, text, 251, 28, 475, 57, color='#e4f0fb', stroke=3)
    elif name in ('text_koukou_mat', 'text_senkou_mat'):
        image = Image.new('RGBA', image.size)
        title, detail = lines
        label(image, title, 251, 22, 490, 38, color='#e4f0fb', stroke=3)
        label(image, detail, 251, 57, 490, size=19, stroke=2)
    elif name in ('text_battle_start', 'text_sel_mode'):
        image = Image.new('RGBA', image.size)
        label(image, text, w // 2, h // 2, w - 12, 28, 'seguisb', '#ffecde', 0, glow='#f18f37')
    elif name.startswith('text_rank_mat_search_s'):
        image = Image.new('RGBA', image.size)
        for i, line in enumerate(lines):
            y = 20 + 34 * i if len(lines) == 2 else 37
            label(image, line, w // 2, y, w - 12, 27, 'seguisb', '#93fffe', 0, glow='#38e5ff')
    else:
        raise ValueError(f'Unknown matchmaking texture: {name}')
    return image
