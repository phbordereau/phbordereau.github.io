#!/usr/bin/env python3
"""Crop the panorama photos to one size, so every banner has the same frame.

Usage, from inside the site folder ("Site web", quoted because of the space):

    cd "Site web"
    python3 crop_panoramas.py images --like images/panorama16.jpg

From the parent folder, quote the paths:

    python3 "Site web/tools/crop_panoramas.py" "Site web/images" --like "Site web/images/panorama16.jpeg"

The folder and the reference image can be given in either order, and the image may be
passed as a plain argument instead of after --like; all of these are equivalent:

    python3 tools/crop_panoramas.py images images/panorama16.jpeg
    python3 tools/crop_panoramas.py --like images/panorama16.jpeg images

Every panorama<N>.* in the folder is centre-cropped to the aspect ratio of the
reference image, resized to its pixel size, and written as panoramaN.jpg next to it.
The height is then reduced by --cut (25% by default), which flattens the banner.
Without a reference image the target is --width x --height (1280 x 437), then cut.

Options
    --like FILE     image whose size is the target
    --cut F         fraction of the height to remove, 0.25 by default; 0 keeps it
    --out DIR       where to write (default: the source folder if it is called images,
                    otherwise ./images)
    --anchor F      where to keep the frame when cropping vertically: 0 = top,
                    0.5 = middle (default), 1 = bottom. Horizontal crops are centred.
    --quality N     JPEG quality, default 88

Run it on the original photos: feeding it an already cropped panoramaN.jpg crops that
file again. Needs Pillow. HEIC input also needs pillow-heif (`pip install pillow-heif`).
"""

import argparse
import re
import sys
from pathlib import Path

from PIL import Image, ImageOps

try:                       # HEIC, which is what an iPhone writes
    import pillow_heif

    pillow_heif.register_heif_opener()
except ImportError:
    pass

EXTENSIONS = {".jpg", ".jpeg", ".jpe", ".png", ".heic", ".heif", ".tif", ".tiff"}


def target_size(like, width, height):
    if like:
        with Image.open(like) as im:
            im = ImageOps.exif_transpose(im)
            return im.size
    return width, height


def crop_to_ratio(image, ratio, anchor):
    """Crop to width/height == ratio, keeping the frame at `anchor` vertically."""
    w, h = image.size
    if w / h > ratio:                       # too wide: cut the sides, centred
        new_w = max(1, round(h * ratio))
        left = (w - new_w) // 2
        box = (left, 0, left + new_w, h)
    else:                                   # too tall: cut top and bottom
        new_h = max(1, round(w / ratio))
        top = max(0, min(h - new_h, round((h - new_h) * anchor)))
        box = (0, top, w, top + new_h)
    return image.crop(box)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paths", nargs="+", metavar="PATH",
                    help="the folder holding the panoramas, and optionally the reference image")
    ap.add_argument("--like", help="image whose size is the target")
    ap.add_argument("--width", type=int, default=1280)
    ap.add_argument("--height", type=int, default=437)
    ap.add_argument("--out", default=None)
    ap.add_argument("--anchor", type=float, default=0.5)
    ap.add_argument("--cut", type=float, default=0.25,
                    help="fraction of the height removed after cropping, default 0.25")
    ap.add_argument("--quality", type=int, default=88)
    args = ap.parse_args()

    source = None
    like = Path(args.like).expanduser() if args.like else None
    for arg in args.paths:
        path = Path(arg).expanduser()
        if path.is_dir():
            source = path
        elif path.is_file() and path.suffix.lower() in EXTENSIONS:
            like = like or path
        else:
            sys.exit("not a folder and not an image: %s" % arg)
    if source is None:
        sys.exit("give the folder that holds the panoramas, e.g.\n"
                 "  python3 tools/crop_panoramas.py web/images --like web/images/panorama16.jpeg")

    width, height = target_size(like, args.width, args.height)
    cut = min(max(args.cut, 0.0), 0.9)
    height = max(1, round(height * (1.0 - cut)))
    ratio = width / height
    if args.out:
        out = Path(args.out).expanduser()
    else:
        out = source if source.name.lower() == "images" else Path("images")
    out.mkdir(parents=True, exist_ok=True)

    files = sorted(p for p in source.iterdir()
                   if p.suffix.lower() in EXTENSIONS and "panorama" in p.stem.lower())
    if not files:
        sys.exit("no panorama files in %s" % source)

    print("source: %s" % source)
    print("target: %d x %d px (%.2f:1), height cut by %d%% -> %s"
          % (width, height, ratio, round(cut * 100), out))
    for path in files:
        number = re.search(r"(\d+)", path.stem)
        name = "panorama%s.jpg" % number.group(1) if number else path.stem.lower() + ".jpg"
        with Image.open(path) as im:
            im = ImageOps.exif_transpose(im).convert("RGB")
            before = im.size
            im = crop_to_ratio(im, ratio, args.anchor)
            im = im.resize((width, height), Image.LANCZOS)
            im.save(out / name, quality=args.quality, optimize=True)
        print("  %-22s %sx%s  ->  %s" % (path.name, before[0], before[1], name))


if __name__ == "__main__":
    main()
