"""Orange ink, split lighting, and edge lettering for a concert-poster cover."""
import math
from random import Random

from PIL import Image, ImageChops, ImageDraw, ImageOps

from cover_layout import (BRUSH, SIZE, available_sans, crop_box, dry_brush, ink_mask,
                          intersects, projected_subject, text_font)


def concert_light(frame, face_x):
    gray = ImageOps.autocontrast(ImageOps.grayscale(frame), cutoff=(0.25, 0.4))
    cool = ImageOps.colorize(gray, black="#06354D", mid="#267F9A", white="#C8DDE0", midpoint=138)
    # Give the blue field a broad stage wash without flattening facial detail.
    wash = Image.new("L", (60, 80))
    wash.putdata([round(128 * math.exp(-((x/60 - 0.02)**2 + (y/80 - 0.55)**2) / 0.44))
                  for y in range(80) for x in range(60)])
    shadows = gray.point(lambda v: max(0, 200 - v))
    cool = Image.composite(Image.new("RGB", SIZE, "#54B3CE"), cool,
                           ImageChops.multiply(wash.resize(SIZE, Image.Resampling.BICUBIC), shadows))
    warm = ImageOps.colorize(gray, black="#252B3E", mid="#E25722", white="#FFC89C", midpoint=115)
    # Simulate a narrow side light. Preserve blue shadows outside the lit subject.
    split = Image.new("L", (SIZE[0], 1))
    radius = 0.17 * SIZE[0]
    split.putdata([round(250 * math.exp(-((x - face_x + radius * 0.75) / radius) ** 2)
                         / (1 + math.exp((x - face_x) / 12))) for x in range(SIZE[0])])
    light = ImageChops.multiply(split.resize(SIZE), gray.point(lambda v: min(255, 5 * v)))
    image = Image.composite(warm, cool, light)
    grain = Image.frombytes("L", SIZE, Random(443).randbytes(SIZE[0] * SIZE[1]))
    return ImageChops.add(image, grain.point(lambda v: 125 + v // 43).convert("RGB"), offset=-128)


def ink_band(height, seed):
    # Long, overlapping bristle trails follow a slanted stroke across the sheet.
    rng = Random(seed)
    width = SIZE[0]
    band = Image.new("L", (width, height))
    pen = ImageDraw.Draw(band)
    ridge = [round(22 + 0.052*x + 16*math.sin(x/103) + 9*math.sin(x/47))
             for x in range(width)]
    pen.polygon([(x, ridge[x]) for x in range(width)] + [(width, height), (0, height)], fill=255)
    for _ in range(240):
        x = rng.randrange(width)
        y = ridge[x] + rng.randrange(-13, 18)
        length = rng.randrange(10, 115)
        pen.polygon([(x, y), (x + length, y + rng.randrange(-13, 3)),
                     (x + 6, y + rng.randrange(1, 6))], fill=rng.choice((0, 255, 255)))
    return band


def fit_mask(mask, width, height):
    factor = min(width / mask.width, height / mask.height)
    return mask.resize((max(1, round(mask.width * factor)), max(1, round(mask.height * factor))),
                       Image.Resampling.LANCZOS)


def headline_cover(scene, lines, font, palette, protected):
    width, height = SIZE
    # Fit measured ink bounds so that every stroke is inside the title area.
    masks = [fit_mask(ink_mask(line, font), width - 152, 198 if len(lines) == 1 else 138)
             for line in lines]
    gap = 16
    ink_height = sum(mask.height for mask in masks) + gap * (len(masks) - 1)
    top = 82
    band_height = top + ink_height + 111
    portrait_top = protected[1] if protected else 0
    offset = max(0, round(band_height + 18 - portrait_top))
    poster = Image.new("RGB", SIZE, palette["accent_color"])
    poster.paste(scene, (0, offset))
    band = ImageOps.flip(ink_band(band_height, 101))
    paper = Image.new("RGB", band.size, palette["accent_color"])
    grain = Image.frombytes("L", band.size, Random(443).randbytes(width * band_height))
    paper = ImageChops.add(paper, grain.point(lambda v: 124 + v // 32).convert("RGB"), offset=-128)
    poster.paste(paper, (0, 0), band)
    y = top
    for mask in masks:
        poster.paste(palette["title_color"], ((width-mask.width)//2, y), mask)
        y += mask.height + gap
    return poster


def render_poster(frame, lines, font, style, palette, focus, zoom, fit, subject, position):
    width, height = SIZE
    # Reserve a solid title strip. For upper or middle faces keep it below the portrait.
    top_title = position == "top"
    band_height = 292 if len(lines) == 2 else 250
    crop = crop_box(frame.size, focus, zoom, subject) if fit == "crop" else None
    if not crop and fit == "crop":
        crop = crop_box(frame.size, focus, 1, subject)
    protected = projected_subject(subject, crop) if subject and crop else None
    if protected:
        def covers_subject(at_top):
            return protected[1] < band_height if at_top else protected[3] > height - band_height
        if covers_subject(top_title):
            top_title = not top_title
            if covers_subject(top_title):
                crop = None
    if crop:
        scene = frame.crop(crop).resize(SIZE, Image.Resampling.LANCZOS)
    else:
        inset = ImageOps.contain(frame, (width, height - band_height - 48), Image.Resampling.LANCZOS)
        x = (width - inset.width) // 2
        y = (height - band_height - inset.height) // 2 + (band_height if top_title else 0)
        scene = Image.new("RGB", SIZE, (5, 8, 14))
        scene.paste(inset, (x, y))
        if subject:
            sx, sy = inset.width/frame.width, inset.height/frame.height
            protected = (x+subject[0]*sx, y+subject[1]*sy, x+subject[2]*sx, y+subject[3]*sy)
    face_x = (protected[0] + protected[2]) / 2 if protected else width * 0.51
    image = concert_light(scene, face_x)
    if style.get("source_color_mix"):
        image = Image.blend(image, scene, style["source_color_mix"])
    if style.get("whole_title"):
        return headline_cover(image, lines, font, palette, protected)
    orange = palette["accent_color"]
    letters = [c for c in "".join(lines) if c.isalnum()]
    slots = [(-48, 205, -10), (width-230, 110, 8), (-60, 800, 11), (width-202, 825, -8)]
    for char, (x, y, angle) in zip(letters, slots):
        brush = text_font(char, 396, (style.get("title_font"), BRUSH, *available_sans()))
        mark = fit_mask(ink_mask(char, brush), 343, 415)
        mark = dry_brush(mark, ord(char)).rotate(angle, Image.Resampling.BICUBIC, expand=True)
        if protected and intersects((x, y, x+mark.width, y+mark.height), protected, margin=22):
            # Leave the portrait intact. A top-corner glyph can bleed off the paper.
            y = round(protected[1] - mark.height - 28) if y < height/2 else round(protected[3] + 28)
            if y + mark.height < 0.32 * mark.height or y > height - band_height:
                continue
        image.paste(orange, (x, y), mark)

    band = ink_band(band_height, 101)
    lip = ink_band(98, 78)
    if top_title:
        image.paste(orange, (0, 0), ImageOps.flip(band))
        if not protected or protected[3] < height - lip.height:
            image.paste(orange, (0, height-lip.height), lip)
    else:
        image.paste(orange, (0, height-band.height), band)
        if not protected or protected[1] > lip.height:
            image.paste(orange, (0, 0), ImageOps.flip(lip))

    label = style["subtitle"].strip()
    if label:
        small = text_font(label, 42, (style.get("subtitle_font"), *available_sans()))
        mark = fit_mask(ink_mask(label, small), 615, 46)
        left = (width - mark.width) // 2
        top = height - 180 if top_title else 132
        if not protected or not intersects((left, top, left+mark.width, top+mark.height), protected):
            image.paste(orange, (left, top), mark)
            ImageDraw.Draw(image).line((left, top+mark.height+10, left+mark.width, top+mark.height+10),
                                       fill=orange, width=2)

    y = 26 if top_title else height - band_height + 99
    max_height = 78 if len(lines) == 2 else 117
    for line in lines:
        mask = fit_mask(ink_mask(line, font), width-124, max_height)
        image.paste(palette["title_color"], (60, y), mask)
        y += max_height + 3
    return image
