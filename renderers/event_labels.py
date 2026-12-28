from PIL import Image, ImageColor, ImageFilter

from .mode_credit_ja import label
from .total_result_ja import title
from .ver07_panels import CLEAR, extend


def metallic(size, text, width, height, face, colors, edge, stroke, glow, horizontal=False):
    # size the visible glyphs, not the font's ascender and descender space.
    layer = Image.new('RGBA', (width * 2, height * 2))
    label(layer, text, width, height, width * 2, height, face, stroke=0)
    mask = layer.getchannel('A')
    mask = mask.crop(mask.getbbox()).resize((width, height), Image.Resampling.LANCZOS)
    alpha = Image.new('L', size)
    alpha.paste(mask, ((size[0] - width) // 2, (size[1] - height) // 2))

    # a sharp midpoint gives the lettering a reflected highlight.
    ramp = Image.new('RGB', (1, len(colors)))
    ramp.putdata([ImageColor.getrgb(c) for c in colors])
    if horizontal:
        ramp = ramp.transpose(Image.Transpose.TRANSPOSE)
    fill = ramp.resize(size).convert('RGBA')
    fill.putalpha(alpha)
    outline = alpha.filter(ImageFilter.MaxFilter(stroke * 2 + 1)) if stroke else alpha
    im = Image.new('RGBA', size, glow)
    im.putalpha(outline.filter(ImageFilter.GaussianBlur(9)))
    if stroke:
        border = Image.new('RGBA', size, edge)
        border.putalpha(outline)
        im.alpha_composite(border)
    im.alpha_composite(fill)
    return im


def awards(source, text):
    name = source.stem
    if name == 'tex_ticket_ouen':
        return badges(source, text)
    size = Image.open(source).size
    if name == 'text_god_skill':
        return metallic(size, text, 212, 216 if size[1] == 276 else 234, 'segoescb',
                        ['#ffc65b', '#fff077', '#c59429', '#f2b54d'], None, 0, '#ffdf96', True)
    if name.startswith('answer_'):
        correct = name == 'answer_correct'
        light, dark = ('#ffa2db', '#da86b8') if correct else ('#72f3c9', '#53b89c')
        return metallic(size, text, 682 if correct else 848, 208, 'ariblk',
                        [light, light, 'white', 'white', '#939393', dark, light, light],
                        '#40673a', 5, 'black')
    if name == 'text_cs_bpls3_title':
        return metallic(size, text, 806, 46, 'arialbi',
                        ['#666666', 'black', 'black', '#ffffff', '#057480', '#00436c'],
                        'yellow', 2, '#454924')
    gold = name == 'txt_title_2'
    base, edge = {'txt_title_2': ('#e0cb54', '#836717'),
                  'txt_title_3': ('#c3c0b6', '#1d1819'),
                  'txt_title_4': ('#ca8658', '#632c51')}[name]
    return metallic(size, text, 396 if gold else 316, 77, 'arialbi',
                    [base, base, 'white', 'white', base, base, 'white', 'white'],
                    edge, 3, '#fff9cd' if gold else 'white')


def skill(source, text):
    im = Image.open(source)
    if source.stem == 'text_change_mode_skill':
        im.paste(CLEAR, (201, 0, im.width, im.height))
        label(im, text, 310, 33, 210, 22, stroke=2)
        return im

    # match the four animated tiles to their combined motion-blur frame.
    return title(im.size, source.stem, text.split('|'), width=176, height=175)


def play_data(source, text):
    im = Image.open(source)
    name = source.stem
    if name.startswith('banner_'):
        pro = name == 'banner_player_pro'
        y = 21 if pro else 46
        # repeat one full diagonal stripe across the center of the ribbon.
        x = 46 if pro else 39
        stripe = im.crop((x, y - 13, x + 15, y + 13))
        for left in range(x + 15, 217 if not pro else 221, 15):
            im.paste(stripe, (left, y - 13))
        label(im, text, 146 if pro else 135, y, 160 if pro else 174, 21,
              'arialbi', '#fff090' if pro else 'white', 2)
    elif name.startswith('text_chance'):
        im = Image.new('RGBA', im.size)
        up = name.endswith('_up')
        for line, y in zip(text.split('|'), (60, 91), strict=True):
            label(im, line, 76, y, 144, 30, 'timesbd', '#fff7ab' if up else '#9fc6ff',
                  2, '#30210b' if up else '#001331')
    elif name.startswith('txt_score'):
        im = Image.new('RGBA', im.size)
        label(im, text, 63, 9, 121, 16, stroke=0)
    else:
        ink = {'green': '#d3ffb5', 'green2': '#d3ffb5', 'jacket': '#8bffe0',
               'orange': '#ff9d71', 'panel': '#79baff', 'track': '#ff8adb',
               'with_music': '#ff8adb'}[name.removeprefix('tex_mat_text_')]
        y = 91 if name.endswith('with_music') else im.height - 70
        size = 51 if y == 91 else 65
        im.paste(CLEAR, (0, 0 if y == 91 else y - 40, im.width, im.height))
        label(im, text, 141, y + 8, 252, size, 'timesbd', ink + '66', 0, glow=ink)
        label(im, text, 141, y, 252, size, 'timesbd', ink, 0, glow=ink)
    return im


def stamps(source, text):
    im = Image.open(source)
    name = source.stem
    if name == 'box_stamp_progress':
        extend(im, 125, 22, 15, 118, 38)
        label(im, text, 26, 26, 90, 17, stroke=0, left=True)
    elif name == 'text_cs_bpls3_title':
        return awards(source, text)
    elif name == 'reward_03_':
        im.paste(CLEAR, (0, 33, 52, 52))
        label(im, text, 26, 42, 45, 14, color='#deff98', stroke=0, glow='#bbff45')
    else:
        im = Image.new('RGBA', im.size)
        if name == 'text_cs_bpls3_title_setsumei':
            label(im, text, 509, 17, 1012, 26, 'arialbi', stroke=2)
        elif name == 'text_stamp_sel':
            label(im, text, 541, 18, 425, 23, color='#ffec12', stroke=0, glow='#9f7124')
        elif name == 'text_appeal_title':
            label(im, text, 72, 11, 139, 19, color='#d0ff91', stroke=0)
        else:
            label(im, text, 73, 12, 144, 22, 'ariblk', stroke=0)
    return im


def badges(source, text):
    im = Image.open(source)
    name = source.stem
    if name == 'variantgate':
        im.paste(CLEAR, (405, 49, 795, 80))
        label(im, text, 600, 64, 385, 23, 'timesbd', stroke=0)
    elif name == 'icon_freep':
        disk = Image.new('RGBA', im.size, '#e62186')
        disk.putalpha(im.getchannel('A').filter(ImageFilter.MinFilter(11)))
        im.alpha_composite(disk)
        layer = Image.new('RGBA', im.size)
        for line, y, width, size in zip(text.split('|'), (39, 68, 99),
                                        (98, 119, 102), (18, 23, 28), strict=True):
            label(layer, line, 71, y, width, size, 'ariblk',
                  '#ffed15' if y == 99 else 'white', 0)
        im.alpha_composite(layer.rotate(8, Image.Resampling.BICUBIC))
    elif name == 'tex_ticket_ouen':
        im.paste('#241605', (6, 13, 132, 72))
        label(im, text, 69, 42, 123, 36, 'timesbd', '#ffdf81', 1, glow='#ef9b26')
    else:
        im = Image.new('RGBA', im.size)
        if name == 'text_describe':
            label(im, text, 451, 14, 861, 24, color='yellow', stroke=0)
        elif name == 'text_tamaadv_lap':
            label(im, text, 34, 12, 56, 18, stroke=2, edge='#221a61')
        else:
            label(im, text, 31, 8, 58, 12, 'ariblk', '#cde7a0', 0)
    return im


RENDERERS = {
    'game_over_2026vn': awards,
    'ms_sel': badges,
    'my_room_en': badges,
    'play_data': play_data,
    'play_data_ja': play_data,
    'quiz': awards,
    'skill_sel': awards,
    'skill_sel_en': skill,
    'stamp_bonus': stamps,
    'stamp_bonus_en': stamps,
    'submonitor_achievement': stamps,
    'title': badges,
    'total_result': awards,
    'variantgate': badges,
}
