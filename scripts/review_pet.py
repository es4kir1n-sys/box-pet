"""Place the source, one native pose and the two style anchors on a review sheet."""

import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps


BODY_TYPE_REFERENCES = {
    "slender": (("Frost Horn", "slender-frost.png"), ("Taro Mint", "slender-taro.png")),
    "compact": (("Silverflower", "compact-silver.png"), ("Golden Cat", "compact-golden.png")),
}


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
        sheet = Image.new("RGB", (1080, 510), "#30303a")
        draw = ImageDraw.Draw(sheet)
        ref = ImageOps.contain(ImageOps.exif_transpose(original).convert("RGBA"), (452, 438))
        sheet.paste(ref, (12 + (452 - ref.width) // 2, 40 + (438 - ref.height) // 2), ref)
        draw.text((12, 12), "Character source", fill="white")
        if body_type:
            samples = [(f"{body_type.title()}: {name}", assets / "body-types" / file)
                       for name, file in BODY_TYPE_REFERENCES[body_type]]
        else:
            samples = [("Style: Golden Cat", assets / "golden-cat.png"),
                       ("Style: Silverflower", assets / "silverflower.png")]
        for i, (label, filename) in enumerate([("Candidate", None), *samples]):
            tile = frame
            if filename:
                with Image.open(filename) as sample:
                    if body_type:
                        tile = sample.resize((48, 48), Image.Resampling.NEAREST).convert("RGBA")
                    else:
                        tile = sample.crop((0, 0, 48, 48)).convert("RGBA")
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
