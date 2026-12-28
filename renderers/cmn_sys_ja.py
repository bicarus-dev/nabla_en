from PIL import Image

from .mode_credit_ja import label


def render(source, text):
    with Image.open(source) as original:
        image = original.copy()

    # only the controller diagrams reach the top of the strip.
    alpha = image.getchannel('A')
    spans = []
    for x in range(image.width):
        if alpha.getpixel((x, 4)):
            if not spans or x - spans[-1][1] > 10:
                spans.append([x, x + 1])
            else:
                spans[-1][1] = x + 1

    captions = text.split('|')
    if len(spans) != len(captions):
        raise ValueError(f'{source.name}: expected {len(spans)} captions, got {len(captions)}')

    for i, caption in enumerate(captions):
        start = spans[i][1]
        end = spans[i + 1][0] if i + 1 < len(spans) else image.width
        image.paste((255, 255, 255, 0), (start, 0, end, image.height))
        gold = source.stem == 'text_op_generator' and i == 0
        last = i == len(spans) - 1
        label(image, caption, start + 13 if last else (start + end) // 2,
              image.height // 2, end - start - 14, size=20, stroke=2, left=last,
              color='#ffd884' if gold else 'white', edge='#704b04' if gold else 'black')
    return image
