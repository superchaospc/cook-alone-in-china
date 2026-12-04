#!/usr/bin/env python3
"""Typeset matched mobile covers from a painted episode still."""
import argparse
import io
import math
import os
from pathlib import Path
import subprocess
import tempfile

from PIL import Image, ImageDraw, ImageFont, ImageOps

FONT = Path(__file__).resolve().parents[1] / "assets" / "Anton-Regular.ttf"


def poster(frame, height, center):
    # Design at 1080 wide, then downsample once for the smaller deliverable.
    width = 1080
    im = ImageOps.fit(frame, (width, height), method=Image.Resampling.LANCZOS, centering=(center, 0.5))
    fade = Image.new("L", (1, height))
    fade.putdata([round(165 * max(0, min(1, (.31 - y/height)/.24))) for y in range(height)])
    im.paste((8, 15, 16), (0, 0, width, height), fade.resize(im.size))
    draw = ImageDraw.Draw(im)
    cream, yellow = (255, 248, 232), (255, 211, 41)
    title = ImageFont.truetype(str(FONT), 212)
    x = (width - title.getlength("COOK ALONE"))/2
    if height == 1920:
        # The observed Shorts channel card center-crops the cover to 2:3.
        # Leave another 48 px above the title at the final 720 px width.
        card_height = width * 3 // 2
        top = (height - card_height) // 2 + 72
    else:
        # Allow 48 px of trial trimming and 48 px of breathing room at 720 wide.
        top = round(height * .10)
    for label, offset, color in [("COOK", 0, cream), ("ALONE", title.getlength("COOK "), yellow)]:
        draw.text((x + offset, top), label, font=title, fill=color, anchor="lt")
    # Keep the smaller line widely tracked, like the approved cover.
    sub = ImageFont.truetype(str(FONT), 60)
    text, tracking = "IN CHINA", 12
    line_width = sub.getlength(text) + tracking*(len(text)-1)
    start = (width - line_width)/2
    pen = start
    y = top + 205
    for char in text:
        draw.text((pen, y), char, font=sub, fill=cream, anchor="lt")
        pen += sub.getlength(char) + tracking
    draw.line((x+4, y+24, start-30, y+24), fill=cream, width=3)
    draw.line((width-start+30, y+24, width-x-4, y+24), fill=cream, width=3)
    return im.resize((720, height*2//3), Image.Resampling.LANCZOS)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path, help="Painted cover artwork, or a source video for the legacy frame layout")
    p.add_argument("seconds", type=float, nargs="?", help="Legacy video mode only: source timestamp")
    p.add_argument("output", type=Path)
    p.add_argument("--center", type=float, default=.48, help="Horizontal crop bias, 0 to 1")
    args = p.parse_args()
    if not 0 <= args.center <= 1:
        p.error("Center must be between 0 and 1")
    if args.seconds is None:
        with Image.open(args.source) as artwork:
            frame = ImageOps.exif_transpose(artwork).convert("RGB")
    else:
        if not math.isfinite(args.seconds) or args.seconds < 0:
            p.error("Invalid timestamp")
        data = subprocess.check_output(["ffmpeg", "-nostdin", "-v", "error", "-ss", str(args.seconds),
            "-i", str(args.source), "-frames:v", "1", "-f", "image2pipe", "-c:v", "png", "-"])
        if not data:
            p.error("No frame at the requested timestamp")
        frame = Image.open(io.BytesIO(data)).convert("RGB")
    args.output.mkdir(parents=True, exist_ok=True)
    names = ("Cover-3x4.jpg", "Cover-9x16.jpg")
    with tempfile.TemporaryDirectory(dir=args.output) as tmp:
        work = Path(tmp)
        for height, name in zip((1440,1920), names):
            poster(frame, height, args.center).save(work/name, quality=92, subsampling=0)
        installed = []
        try:
            for name in names:
                os.link(work/name, args.output/name)
                installed.append(args.output/name)
        except OSError:
            for path in installed:
                path.unlink()
            raise
    print(*installed, sep="\n")


if __name__ == "__main__":
    main()
