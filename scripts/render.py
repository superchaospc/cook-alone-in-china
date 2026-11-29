#!/usr/bin/env python3
"""Finish an SDR 4:3 diary from a source, optional frame ranges, ASS and a locked mix."""
import argparse
from fractions import Fraction
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

ASSETS = Path(__file__).resolve().parents[1] / "assets"


def probe(path):
    return json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)
    ]))


def ranges(path):
    items = json.loads(path.read_text())
    if not isinstance(items, list) or not items:
        raise ValueError("Expected a nonempty array of [first_frame, end_exclusive] pairs")
    last = 0
    for pair in items:
        if not isinstance(pair, list) or len(pair) != 2 or any(type(n) is not int for n in pair):
            raise ValueError(f"Invalid frame range: {pair!r}")
        start, end = pair
        if not last <= start < end:
            raise ValueError("Frame ranges must be ordered, positive-length and disjoint")
        last = end
    return items


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("source", "mix", "captions", "output"):
        p.add_argument(name, type=Path)
    p.add_argument("--keep", type=Path, help="JSON frame ranges on the 30 fps source timeline")
    p.add_argument("--badge", type=Path, default=ASSETS / "series-badge.png")
    args = p.parse_args()
    dest = args.output.resolve()
    if dest.exists():
        p.error("Choose a new output path")
    if dest.suffix.lower() != ".mp4":
        p.error("Output must be an MP4")
    video = next(s for s in probe(args.source)["streams"] if s["codec_type"] == "video" and not s.get("disposition", {}).get("attached_pic"))
    if (video.get("sample_aspect_ratio", "1:1") not in ("1:1", "N/A") or
            any(s.get("rotation", 0) for s in video.get("side_data_list", [])) or
            video.get("color_transfer") in ("smpte2084", "arib-std-b67")):
        p.error("Prepare a square-pixel, display-oriented SDR master first")
    if 3 * video["width"] < 4 * video["height"]:
        p.error("The default full-height 4:3 crop needs a landscape source")
    hz = Fraction(video["avg_frame_rate"])
    filters = ["setpts=PTS-STARTPTS"]
    if abs(float(hz) - 60) < 0.001 and video.get("r_frame_rate") == "60/1":
        filters.append("select='not(mod(n,2))'")
    filters.append("fps=30")
    expected_frames = None
    if args.keep:
        keep = ranges(args.keep)
        filters.append("select='" + "+".join(f"between(n,{a},{b-1})" for a,b in keep) + "'")
        expected_frames = sum(end - start for start,end in keep)
    filters += ["setpts=N/(30*TB)", "crop=trunc(ih*4/3/2)*2:ih", "scale=1440:1080:flags=lanczos", "setsar=1"]
    graph = "[0:v:0]" + ",".join(filters) + "[base];[base][1:v]overlay=W-w:0,ass=diary.ass[out]"
    mix = next(s for s in probe(args.mix)["streams"] if s["codec_type"] == "audio")
    mix_duration = float(mix["duration"])
    if abs(float(mix.get("start_time", 0))) > 0.05:
        p.error("Align the mix start to zero before rendering")
    audio_codec = ["-c:a", "copy"] if mix["codec_name"] == "aac" else ["-c:a", "aac", "-b:a", "256k"]
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
        work = Path(tmp)
        shutil.copyfile(args.captions, work / "diary.ass")
        candidate = work / "video.mp4"
        subprocess.run([
            "ffmpeg", "-v", "error", "-nostdin", "-n", "-i", str(args.source.resolve()),
            "-i", str(args.badge.resolve()), "-i", str(args.mix.resolve()), "-filter_complex", graph,
            "-map", "[out]", "-map", "2:a:0", "-c:v", "libx264", "-preset", "fast", "-crf", "16",
            "-pix_fmt", "yuv420p", *audio_codec, "-metadata:s:a:0", "language=eng",
            "-movflags", "+faststart", str(candidate)
        ], cwd=work, check=True)
        picture, sound = probe(candidate)["streams"]
        frames = int(picture["nb_frames"])
        if expected_frames is not None and frames != expected_frames:
            raise ValueError("Source did not supply every requested frame")
        if (picture["width"], picture["height"]) != (1440, 1080) or sound["codec_type"] != "audio":
            raise ValueError("Unexpected output streams")
        if not math.isclose(frames / 30, mix_duration, abs_tol=0.05):
            raise ValueError("The locked mix duration and picture duration differ")
        subprocess.run(["ffmpeg", "-v", "error", "-xerror", "-i", str(candidate), "-f", "null", "-"], check=True)
        os.link(candidate, dest)
    print(f"{dest} ({frames} frames, {frames/30:.3f} s)")


if __name__ == "__main__":
    main()
