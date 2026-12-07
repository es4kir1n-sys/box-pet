"""Place the source, one native pose and the two style anchors on a review sheet."""

import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps


def review(source, pose, output):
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
        sheet = Image.new("RGB", (1080, 510), "#30303a")
        draw = ImageDraw.Draw(sheet)
        ref = ImageOps.contain(ImageOps.exif_transpose(original).convert("RGBA"), (452, 438))
        sheet.paste(ref, (12 + (452 - ref.width) // 2, 40 + (438 - ref.height) // 2), ref)
        draw.text((12, 12), "Character source", fill="white")
        for i, (label, filename) in enumerate([
            ("Candidate", None), ("Style: Golden Cat", "golden-cat.png"),
            ("Style: Silverflower", "silverflower.png")
        ]):
            tile = frame
            if filename:
                with Image.open(assets / filename) as atlas:
                    tile = atlas.crop((0, 0, 48, 48)).convert("RGBA")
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
    args = parser.parse_args()
    review(args.source, args.pose, args.output)
