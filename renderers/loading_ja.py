from PIL import Image

from .mode_credit_ja import label


def render(source, text):
    with Image.open(source) as original:
        image = Image.new('RGBA', original.size)
        if source.stem == 'text_skip_loding':
            image.paste(original.crop((0, 0, 120, original.height)), (0, 0))
            label(image, text, 130, 26, 110, size=21, stroke=2, edge='#222222', left=True)
        elif source.stem == 'text_change_option_loading':
            label(image, text, 246, 17, 456, size=24, face='seguisb', stroke=2)
        else:
            raise ValueError(f'Unknown loading texture: {source.name}')
    return image
