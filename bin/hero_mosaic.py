#!/usr/bin/env python3
"""Build the homepage hero mosaic from a directory of film cover images.

Picks rows * cols covers at random, scales each to a fixed tile, and
tiles them into a single image with ffmpeg. Writes a JPEG and, when cwebp
is available, a WebP next to it, plus a .txt listing the covers used.

Usage:
  python3 bin/hero_mosaic.py [--src DIR] [--rows N] [--cols N] [--seed N]
                             [--tile-width PX] [--gap PX] [--out PATH]
                             [--exclude SUBSTR ...] [--keep LIST.txt]

--exclude drops any cover whose filename contains the substring.
--keep reuses the covers listed in an earlier run's .txt first, then fills
the remaining slots from the shuffled pool.

Defaults produce a 14 x 4 grid at 2x resolution for a 728px column.
"""

import argparse
import os
import random
import shutil
import subprocess
import sys
import tempfile

ASPECT = 1288 / 1600  # width / height of the source covers


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default=os.path.expanduser("~/gh/notes-private/films/img"))
    ap.add_argument("--rows", type=int, default=4)
    ap.add_argument("--cols", type=int, default=14)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--tile-width", type=int, default=104, help="tile width in px at output scale")
    ap.add_argument("--gap", type=int, default=4, help="gap between tiles in px at output scale")
    ap.add_argument("--out", default="img/hero/mosaic.jpg")
    ap.add_argument("--exclude", nargs="*", default=[], help="filename substrings to drop")
    ap.add_argument("--keep", help="a previous run's .txt whose covers are reused first")
    ap.add_argument("--db", default=os.path.expanduser("~/gh/tbm/db/derived"),
                    help="tbm derived tables, used to count videos for the caption")
    args = ap.parse_args()

    def ok(f):
        return not any(x in f for x in args.exclude)

    files = sorted(f for f in os.listdir(args.src)
                   if f.lower().endswith((".jpg", ".jpeg", ".png")) and ok(f))
    n = args.rows * args.cols
    if len(files) < n:
        sys.exit(f"need {n} images, found {len(files)}")

    chosen = []
    if args.keep:
        with open(args.keep) as fh:
            prev = [ln.strip() for ln in fh if ln.strip() and "=" not in ln]
        chosen = [f for f in prev if f in files][:n]

    rng = random.Random(args.seed)
    pool = [f for f in files if f not in chosen]
    rng.shuffle(pool)
    chosen += pool[: n - len(chosen)]
    rng.shuffle(chosen)

    tw = args.tile_width
    th = round(tw / ASPECT)

    with tempfile.TemporaryDirectory() as tmp:
        for i, f in enumerate(chosen):
            os.symlink(os.path.join(args.src, f), os.path.join(tmp, f"{i:04d}.jpg"))
        vf = (
            f"scale={tw}:{th}:force_original_aspect_ratio=increase,"
            f"crop={tw}:{th},"
            f"tile={args.cols}x{args.rows}:padding={args.gap}:margin=0:color=white"
        )
        os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
        subprocess.run(
            ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
             "-reinit_filter", "0",
             "-i", os.path.join(tmp, "%04d.jpg"),
             "-vf", vf, "-frames:v", "1", "-q:v", "2", args.out],
            check=True,
        )

    if shutil.which("cwebp"):
        webp = os.path.splitext(args.out)[0] + ".webp"
        subprocess.run(["cwebp", "-quiet", "-q", "86", args.out, "-o", webp], check=True)
        print(webp)
    print(args.out)

    total = count_videos(args.db)
    caption = f"Covers from a selection of {n} out of {total:,} videos from our collection."
    print(caption)
    with open(os.path.splitext(args.out)[0] + ".txt", "w") as fh:
        fh.write(f"seed={args.seed} rows={args.rows} cols={args.cols} tile_width={tw} gap={args.gap}\n")
        fh.write(f"caption={caption}\n")
        fh.write("\n".join(chosen) + "\n")


def count_videos(db):
    """Number of video files in the corpus: film files plus series episodes."""
    import json
    total = 0
    for name in ("films_file.json", "series_file.json"):
        path = os.path.join(db, name)
        if os.path.exists(path):
            with open(path) as fh:
                total += len(json.load(fh))
    return total


if __name__ == "__main__":
    main()
