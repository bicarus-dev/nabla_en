from PIL import Image

from .mode_credit_ja import label

CLEAR = (0, 0, 0, 0)
AMBER = '#ffb235'


def extend(im, x, left, top, right, bottom):
    # continue the panel's vertical shading through the old caption.
    strip = im.crop((x, top, x + 1, bottom))
    im.paste(strip.resize((right - left, bottom - top)), (left, top))


def generator(source, text):
    name = source.stem
    im = Image.open(source)
    if name.startswith('box_gene_'):
        extend(im, 130, 23, 54, 117, 73)
        label(im, text, 25, 63, 91, 17, stroke=0, left=True)
    elif name.startswith('tex_no_'):
        extend(im, 40, 43, 207, 231, 227)
        label(im, text, 136, 217, 190, 17, stroke=0)
    elif name == 'text_box_pc':
        im.paste(CLEAR, (22, 52, 103, 77))
        label(im, text, 26, 61, 76, 19, stroke=0, left=True)
    elif name == 'text_box_geneticket':
        ticket, count, expiry = text.split('|')
        im = Image.new('RGBA', im.size)
        label(im, ticket, 127, 24, 203, 18, stroke=0)
        label(im, count, 29, 49, 76, 19, stroke=0, left=True)
        label(im, expiry, 189, 74, 78, 18, color='yellow', stroke=0)
    elif name == 'text_get_item':
        im = Image.new('RGBA', im.size)
        label(im, text, 401, 19, 338, 28)
    else:
        im = Image.new('RGBA', im.size)
        info = name.endswith('_info')
        for i, line in enumerate(text.split('|')):
            label(im, line, 9 if info else 248, 15 + i * 22 if info else 92 + i * 28,
                  860 if info else 620, 19 if info else 23, stroke=0, left=True,
                  glow=None if info else '#c5c5d5')
    return im


def matching(source, text):
    im = Image.open(source)
    name = source.stem
    if name.startswith('text_button'):
        slots = [(163, 71), (163, 120)]
        if name.endswith('_stamp'):
            slots = [(137, 50), (247, 93), (247, 136), (137, 180)]
        for line, (x, y) in zip(text.split('|'), slots, strict=True):
            extend(im, 483, x - 5, y - 14, 450, y + 14)
            label(im, line, x, y, 470 - x, 20, stroke=1, left=True)
    else:
        # keep the original English heading and its blue halo.
        x = {'font_comp': 370, 'font_matching': 342, 'font_message': 282,
             'font_search': 344, 'skiptogo': 0}[name]
        im.paste(CLEAR, (x, 0, im.width, im.height))
        label(im, text, (x + im.width) // 2, im.height // 2, im.width - x - 14,
              24, 'seguisb', stroke=0, glow='#269edc')
    return im


def windows(source, text):
    im = Image.open(source)
    name = source.stem
    lines = text.split('|')
    if name == 'text_card_remind':
        im.paste(CLEAR, (0, 140, 542, 235))
        for line, y in zip(lines, (177, 210), strict=True):
            label(im, line, 225, y, 318, 25, 'segoeui', stroke=0, left=True)
    elif name == 'text_headphone_error':
        extend(im, 94, 97, 30, 394, 85)
        for line, y in zip(lines, (44, 72), strict=True):
            label(im, line, 99, y, 335, 19, color=AMBER, stroke=0, left=True)
    elif name == 'text_headphone_in':
        status, keys, action = lines
        extend(im, 175, 177, 145, 434, 201)
        label(im, status, 180, 157, 300, 19, stroke=0, left=True)
        label(im, keys, 180, 185, 80, 19, color=AMBER, stroke=0, left=True)
        label(im, action, 264, 185, 170, 19, stroke=0, left=True)
    elif name == 'text_op_track_skip':
        for line, x in zip(lines, (361, 578, 794), strict=True):
            extend(im, x + 54, x - 3, 61, x + 48, 90)
            label(im, line, x, 76, 90, 21, stroke=0, left=True)
    elif name == 'win_cmntitle_green':
        extend(im, 330, 338, 33, 722, 60)
        label(im, text, 530, 46, 392, 23, color='#577628', stroke=0)
    elif name.startswith('button_playnow'):
        large = im.width == 402
        x, y = (72, 41) if large else (45, 26)
        # sample the black center, not the white strokes next to the end caps.
        im.paste(im.getpixel((im.width // 2, y // 2)), (x, y - x // 4, im.width - x + 3, y + x // 4 + 1))
        label(im, text, im.width // 2, y, im.width - 2 * x, 31 if large else 20, stroke=0)
    else:
        # restore the speech bubble from above and below the lettering.
        for y in range(96, 139):
            row = 95 if y < 117 else 139
            im.paste(im.crop((323, row, 749, row + 1)), (323, y))
        for line, y in zip(lines, (107, 128), strict=True):
            label(im, line, 536, y, 426, 17, stroke=0,
                  color='#fff36b' if name == 'txt_non' and y == 107 else 'white')
    return im


def card_entry(source, text):
    im = Image.open(source)
    name = source.stem
    lines = text.split('|')
    if name in ('text_inheritance_note_knst', 'text_personal_information_knst'):
        transfer = name == 'text_inheritance_note_knst'
        im.paste(CLEAR, (0, 150 if transfer else 0, im.width, im.height))
        rows = (182, 210, 238, 282, 310, 378) if transfer else (15, 41, 67, 99)
        for line, y in zip(lines, rows, strict=True):
            label(im, line, im.width // 2, y, im.width - 16, 19, 'seguisb',
                  AMBER if y == rows[-1] else 'white', 0)
    elif name == 'txt_touch_pass_icqr':
        tap, scan, wait, phone, use = lines
        im.paste(CLEAR, (0, 0, im.width, 85))
        label(im, tap, 499, 36, 780, 23, stroke=0)
        label(im, scan, 499, 65, 780, 23, stroke=0)
        extend(im, 890, 574, 319, 885, 344)
        label(im, wait, 730, 331, 380, 17, stroke=0)
        extend(im, 495, 498, 399, 898, 445)
        label(im, phone, 696, 411, 405, 17, stroke=1.5)
        label(im, use, 696, 433, 405, 17, stroke=1.5)
    elif name == 'text_pass_touch':
        im.paste(CLEAR, (0, 0, im.width, 27))
        label(im, text, 230, 13, 456, 26, color='#39210f', stroke=0)
    else:
        small = name == 'icon_cardless'
        x, y, w, h = (10, 76, 72, 9) if small else (30, 139, 142, 17)
        im.paste('#252724', (x, y - h // 2, x + w, y + h // 2 + 1))
        label(im, lines[0], im.width // 2, y, w, h, stroke=0)
        if not small:
            extend(im, 60, 69, 169, 133, 192)
            label(im, lines[1], 101, 180, 81, 18, stroke=0,
                  color='yellow' if name.endswith('loading') else '#cccccc')
    return im


def title(source, text):
    if source.stem in ('icon_cardless', 'text_pass_touch'):
        return card_entry(source, text)
    im = Image.open(source)
    im.paste(CLEAR, (55, 0, im.width, im.height))
    ink = '#00ae54' if source.stem.endswith('_ok') else '#ff280f'
    label(im, text, 166, 25, 212, 25, color=ink, stroke=2, edge='white')
    return im


RENDERERS = {
    'generator_valkyrie_ja': generator,
    'matching_music_ja': matching,
    'title_ja': title,
    'card_entry_ja': card_entry,
    'cmn_window': windows,
    'cmn_window_en': windows,
    'cmn_window_ja': windows,
    'submonitor_cmn_window': windows,
    'game_over_en': windows,
}
