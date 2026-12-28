from PIL import Image, ImageDraw, ImageFilter, ImageFont


def label(im, text, cx, cy, width, size=21, face='arialbd', color='white',
          stroke=2.5, edge='black', left=False, glow=None):
    font = ImageFont.truetype(f'{face}.ttf', size * 4)
    pen = round(stroke * 4)
    box = font.getbbox(text, stroke_width=pen)
    layer = Image.new('RGBA', (box[2] - box[0], box[3] - box[1]))
    ImageDraw.Draw(layer).text(
        (-box[0], -box[1]), text, font=font, fill=color, stroke_width=pen, stroke_fill=edge
    )

    w = min(width, round(layer.width / 4))
    h = round(layer.height / 4)
    x = cx if left else cx - w // 2
    y = cy - h // 2
    if w * 4 < layer.width * 0.6 or y < 0 or y + h > im.height or x < 0 or x + w > im.width:
        raise ValueError(f'Text does not fit: {text}')

    layer = layer.resize((w, h), Image.Resampling.LANCZOS)
    if glow:
        halo = Image.new('RGBA', im.size, glow)
        mask = Image.new('L', im.size)
        mask.paste(layer.getchannel('A'), (x, y))
        halo.putalpha(mask.filter(ImageFilter.GaussianBlur(2.5)))
        im.alpha_composite(halo)
    im.alpha_composite(layer, (x, y))


def render(source, text):
    name = source.stem
    im = Image.open(source)
    w, h = im.size
    clear = (0, 0, 0, 0)

    if name.startswith('6_panel_s_text01'):
        im = Image.new('RGBA', im.size)
        label(im, text, 11, 16, 462, left=True)
    elif name.startswith('6_panel'):
        if name.startswith('6_panel_text'):
            im = Image.new('RGBA', im.size)
        else:
            # retain the clipped corners and original panel opacity
            im.paste(im.getpixel((30, 30)), (12, 12, w - 12, h - 12))
        lines = text.split('|')
        if len(lines) > (1 if w == 484 else 2):
            raise ValueError(f'Too many lines: {name}')
        step = 30 if h == 220 else 25
        first_y = h // 2 - (len(lines) - 1) * step // 2
        for i, line in enumerate(lines):
            label(im, line, w // 2, first_y + i * step, w - 32)
    elif name.startswith(('6_pay_text_08', 'fuda_')):
        small = w == 134
        fill = im.getpixel((8, 8))
        im.paste(fill, (6, 6, 128, 25) if small else (9, 8, 157, 30))
        ink = '#414141' if fill[0] == 222 else '#6d3606'
        label(im, text, w // 2, 15 if small else 19, w - 18, 16 if small else 21,
              'seguisb', ink, 0)
    elif name == 'banner_open_kac':
        # extend clean rows from both halves of the beveled gradient
        for y in range(49, 77):
            row = 48 if y < 63 else 77
            im.paste(im.crop((137, row, 327, row + 1)), (137, y))
        label(im, text, 232, 63, 190, 24, 'timesbi', '#fde4bc', 0, glow='#ff962c')
    elif name == 'bg_battle_mat_s':
        im.paste(clear, (0, 0, 103, 28))
        label(im, text, 54, 14, 96, 21, 'arialbi', '#fff334', 2)
    elif name == 'text_arena_open':
        im = Image.new('RGBA', im.size)
        label(im, text, 186, 24, 346, 37, 'arialbi', '#ff837d', 2, '#780202')
    elif name == 'text_select_mode':
        im.paste(clear, (44, 0, w, h))
        label(im, text, 48, 21, 385, 25, 'seguisb', '#efe67c', 0, left=True, glow='#ffe266')
    else:
        im = Image.new('RGBA', im.size)
        label(im, text, w // 2, h // 2, w - 6, 22 if w == 126 else 26, stroke=3)
    return im
