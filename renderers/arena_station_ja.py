from PIL import Image, ImageDraw, ImageFont

from .mode_credit_ja import label


def render(source, text):
    with Image.open(source) as original:
        image = original.copy()

    if source.stem == 'ap_base_new':
        balance, total, remaining = text.split('|')
        for caption, y, color in ((balance, 45, 'white'), (total, 87, 'white'),
                                  (remaining, 129, 'yellow')):
            image.paste((0, 0, 0, 255), (115, y - 9, 221, y + 9))
            label(image, caption, 117, y, 145, 18, 'seguisb', color, 0, left=True)
    elif source.stem == 'cursor_shop_base':
        # restore the horizontal stripes and highlight the control names.
        stripe = image.crop((600, 88, 601, 105))
        image.paste(stripe.resize((486, 17)), (90, 88))
        font = ImageFont.truetype('seguisb.ttf', 16)
        draw = ImageDraw.Draw(image)
        x = 91
        for i, prompt in enumerate(text.split(' / ')):
            control, action = prompt.split(': ', 1)
            if i:
                draw.text((x, 96), ' / ', font=font, anchor='lm')
                x += font.getlength(' / ')
            for part, ink in ((control, '#ffad32'), (f': {action}', 'white')):
                draw.text((x, 96), part, font=font, fill=ink, anchor='lm')
                x += font.getlength(part)
        if x > 991:
            raise ValueError(f'Control prompts too wide: {text}')
    else:
        raise ValueError(f'Unknown Arena Station texture: {source.name}')
    return image
