"""Compare one native pose to its source and the Box-pet style examples."""

import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps


BODY_TYPE_REFERENCES = {
    "slender": ("tall-examples.png", ("Frost Horn", "Taro Mint", "Silver Fluff", "Gray Beret", "Rain Window")),
    "compact": ("short-examples.png", ("Silverflower", "Golden Cat", "Silver Fluff", "Gray Beret", "Rain Window")),
}


def reference_poses(assets, body_type):
    if body_type is None:
        for label, filename in (("Golden Cat", "golden-cat.png"), ("Silverflower", "silverflower.png")):
            with Image.open(assets / filename) as source:
                yield label, source.crop((0, 0, 48, 48)).convert("RGBA")
        return

    filename, labels = BODY_TYPE_REFERENCES[body_type]
    cell = 192
    with Image.open(assets / "body-types" / filename) as reference:
        if reference.size != (4 * cell, len(labels) * cell):
            raise ValueError(f"Invalid style sheet dimensions: {filename}")
        for row, label in enumerate(labels):
            stand = reference.crop((0, row * cell, cell, (row + 1) * cell))
            yield label, stand.resize((48, 48), Image.Resampling.NEAREST).convert("RGBA")


def review(source, pose, output, body_type=None):
    if output.resolve() in (source.resolve(), pose.resolve()):
        raise ValueError("Choose an output separate from the two inputs.")
    assets = Path(__file__).resolve().parents[1] / "assets"
    with Image.open(source) as original, Image.open(pose) as frame:
        if frame.size != (48, 48) or frame.format != "PNG":
            raise ValueError("Use one native 48x48 PNG frame.")
        frame = frame.convert("RGBA")
        alpha = frame.getchannel("A")
        if not alpha.getbbox() or any(alpha.histogram()[1:255]):
            raise ValueError("The pose needs visible pixels with hard transparency.")
        if alpha.getextrema() != (0, 255):
            raise ValueError("The pose needs a transparent background.")
        samples = [("Candidate", frame), *reference_poses(assets, body_type)]
        sheet = Image.new("RGB", (480 + 200 * len(samples), 510), "#30303a")
        draw = ImageDraw.Draw(sheet)
        ref = ImageOps.contain(ImageOps.exif_transpose(original).convert("RGBA"), (452, 438))
        sheet.paste(ref, (12 + (452 - ref.width) // 2, 40 + (438 - ref.height) // 2), ref)
        draw.text((12, 12), "Character source", fill="white")
        for i, (label, tile) in enumerate(samples):
            x = 472 + 200 * i
            draw.text((x, 12), label, fill="white")
            sheet.paste(tile, (x + 72, 36), tile)
            large = tile.resize((192, 192), Image.Resampling.NEAREST)
            for y, bg in [(88, "#34313c"), (292, "#efe9e3")]:
                sheet.paste(bg, (x, y, x + 192, y + 192))
                sheet.paste(large, (x, y), large)
        sheet.save(output, format="PNG")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("source", "pose", "output"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--body-type", choices=BODY_TYPE_REFERENCES)
    args = parser.parse_args()
    review(args.source, args.pose, args.output, args.body_type)
