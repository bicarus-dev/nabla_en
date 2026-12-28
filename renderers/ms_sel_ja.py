from PIL import Image

from .mode_credit_ja import label


# caption intervals between the original controller diagrams
CONTROLS = {
    'text_operation_mix_levels_elect': ((52, 193), (340, 444)),
    'txt_change_level': ((46, 146),),
    'txt_op_back': ((168, 322),),
    'txt_operation': ((186, 302), (362, 482), (542, 663)),
    'txt_sort_close': ((68, 124),),
    'txt_sort_select': ((44, 98),),
}


def controls(image, name, lines):
    if name == 'text_sousa_mega_zisen':
        slots = ((181, 254), (314, 426), (484, 615), (770, 868))
    elif name.endswith('_rank'):
        slots = ((406, 480), (540, 653))
    elif name.startswith('text_sousa_mega_'):
        slots = ((311, 385), (445, 557), (618, 749))
    else:
        slots = CONTROLS[name]
    if len(lines) != len(slots):
        raise ValueError(f'{name}: expected {len(slots)} captions')
    size = 16 if name.startswith('txt_') else 18
    for (left, right), line in zip(slots, lines):
        image.paste((0, 0, 0, 0), (left, 0, right, image.height))
        label(image, line, left, image.height // 2, right - left, size, 'seguisb', stroke=0, left=True)


def arena(image, lines):
    # sample the horizontal stripes outside the caption and arrow.
    image.paste(image.crop((38, 9, 39, 30)).resize((242, 21)), (41, 9))
    label(image, lines[0], 43, 20, 236, size=16, stroke=0, left=True)
    if len(lines) > 1:
        image.paste(image.crop((9, 46, 10, 87)).resize((400, 41)), (15, 46))
        if len(lines) == 2:
            label(image, lines[1], 214, 66, 400, 16, 'seguisb', stroke=0)
        else:
            for i, line in enumerate(lines[1:]):
                label(image, line, 20, 56 + 20 * i, 389, 16, 'seguisb', stroke=0, left=True)


def gameout(image, lines):
    title, hold, first, second = lines
    image.paste((211, 250, 105, 255), (8, 2, 157, 22))
    label(image, title, 12, 12, 200, 18, 'seguisb', '#485927', 0, left=True)
    image.paste((0, 0, 0, 0), (17, 66, 143, 87))
    image.paste((0, 0, 0, 0), (147, 31, 463, 84))
    label(image, hold, 79, 75, 130, size=15, stroke=2)
    for y, line in ((45, first), (65, second)):
        label(image, line, 151, y, 310, size=16, stroke=2, left=True)


def render(source, text):
    with Image.open(source) as original:
        image = original.copy()
    name = source.stem
    w, h = image.size
    lines = text.split('|')

    if name in CONTROLS or name.startswith('text_sousa_mega_'):
        controls(image, name, lines)
    elif name.startswith('arena_info'):
        arena(image, lines)
    elif name.startswith('gameout_'):
        gameout(image, lines)
    elif name in ('box_category_sort', 'text_back', 'text_sort'):
        # restore the horizontal gradient from a clean row above the label.
        left, top = (243, 84) if name == 'box_category_sort' else (119, 6)
        image.paste(image.crop((left, top - 1, left + 57, top)).resize((57, 20)), (left, top))
        label(image, text, left + 20, top + 10, 48, 16, 'seguisb', stroke=0)
    elif name in ('rival_ranking', 'score_aver_frame', 'score_top_frame'):
        y = {'rival_ranking': 16, 'score_aver_frame': 22, 'score_top_frame': 22}[name]
        for line in lines:
            image.paste((0, 0, 0, 128), (34, y - 11, 179, y + 11))
            label(image, line, 35, y, 320, size=16, stroke=2, left=True)
            y += 64
    elif name == 'successful_input':
        image.paste(image.crop((80, 21, 81, 50)).resize((140, 29)), (118, 21))
        label(image, text, 188, 35, 274, 24, 'segoeui', '#603a03', 0)
    elif name.startswith('text_lane_preview_back'):
        y = 42 if name == 'text_lane_preview_back' else 27
        if y == 42:
            image.paste((0, 0, 0, 0), (0, 0, w, 25))
            label(image, lines[0], 253, 11, 500, size=18, color='#777777', stroke=0)
        image.paste((0, 0, 0, 0), (185, 25 if y == 42 else 0, w, h))
        label(image, lines[-1], 190, y, 311, size=17, color='#777777', stroke=0, left=True)
    elif name.startswith('text_info_mega_'):
        image = Image.new('RGBA', image.size)
        for i, line in enumerate(lines):
            ink = 'white' if i == 0 and not name.endswith('_rank') else '#fff000'
            y = 36 if len(lines) == 1 else 20 + 32 * i
            label(image, line, 376, y, 732, size=23, color=ink, stroke=0)
    elif name.startswith('text_mega_'):
        image = Image.new('RGBA', image.size)
        label(image, text, 207, 18, 396, size=26, color='#d4fcff', stroke=0, glow='#00ffff')
    elif name.startswith('text_tamaadv_') or name in ('text_level_select', 'text_wait_select'):
        image = Image.new('RGBA', image.size)
        label(image, text, w // 2, h // 2, w - 4, h - 2, 'segoeui', stroke=0)
    else:
        raise ValueError(f'Unknown song selection texture: {source.name}')
    return image
