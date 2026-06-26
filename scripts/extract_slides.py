"""Extract slide-change keyframes from a video and group subtitles per slide.

Pipeline:
1. ffmpeg samples 1 frame every N seconds into <workdir>/frames/
2. Perceptual hash (bottom 20% cropped to ignore caption area) detects slide changes
3. SRT is parsed and deduplicated (YouTube auto-caption rolling lines)
4. Subtitles are grouped by slide time range -> <workdir>/slides.json
5. A human-readable segment summary is written to <workdir>/segments.txt

Usage:
    python extract_slides.py <workdir> [--video video.mp4] [--srt video.en.srt]
                             [--interval 2.0] [--threshold 10]

All print() output is ASCII-only (Windows cp1252 terminals). Files are UTF-8.
Requires: Pillow, imagehash (pip install pillow imagehash), ffmpeg on PATH.
"""

import argparse
import json
import re
import subprocess
from pathlib import Path

from PIL import Image
import imagehash


def extract_frames(video, frames_dir, interval):
    frames_dir.mkdir(exist_ok=True)
    existing = list(frames_dir.glob("f_*.jpg"))
    if existing:
        print(f"frames already extracted: {len(existing)} (delete frames/ to redo)")
        return
    cmd = [
        "ffmpeg", "-i", str(video),
        "-vf", f"fps=1/{interval}",
        "-q:v", "3",
        str(frames_dir / "f_%05d.jpg"),
    ]
    subprocess.run(cmd, check=True, capture_output=True)
    print(f"extracted {len(list(frames_dir.glob('f_*.jpg')))} frames")


def detect_slides(frames_dir, interval, threshold):
    """Return [{frame, start, end}] segments where the visible slide changed."""
    frames = sorted(frames_dir.glob("f_*.jpg"))
    slides = []
    prev_hash = None
    for f in frames:
        idx = int(f.stem.split("_")[1])
        img = Image.open(f)
        w, h = img.size
        cropped = img.crop((0, 0, w, int(h * 0.80)))  # drop caption strip
        h_now = imagehash.phash(cropped)
        if prev_hash is None or (h_now - prev_hash) > threshold:
            slides.append({"frame": f.name, "start": (idx - 1) * interval})
        prev_hash = h_now
    for i, s in enumerate(slides):
        s["end"] = (
            slides[i + 1]["start"] if i + 1 < len(slides)
            else len(frames) * interval
        )
    print(f"detected {len(slides)} slide changes from {len(frames)} frames")
    return slides


def pick_representative_frames(slides, frames_dir, slides_dir, interval):
    """Save one stable frame per segment — picks near the END of each segment so that
    progressive-reveal slides (content that builds up over time) are captured in their
    fully-assembled state, not the partial state at the moment of the first cut."""
    slides_dir.mkdir(exist_ok=True)
    n = len(sorted(frames_dir.glob("f_*.jpg")))
    for i, s in enumerate(slides):
        seg_len = s["end"] - s["start"]
        # Frame index of the last frame inside this segment (one step before next cut).
        # s["end"] is the start time of the NEXT segment, so end/interval gives the
        # first frame that belongs to the next segment; subtract 1 to stay inside ours.
        end_idx = max(int(s["end"] / interval) - 1, 1)
        end_idx = min(end_idx, n)
        # Very short segments (≤ 1 interval): just use start frame to avoid going negative.
        if seg_len <= interval:
            end_idx = min(int(s["start"] / interval) + 1, n)
        dst = slides_dir / f"slide_{i+1:03d}.jpg"
        Image.open(frames_dir / f"f_{end_idx:05d}.jpg").save(dst, quality=82)
        s["image"] = dst.name


TS_RE = re.compile(r"(\d+):(\d+):(\d+)[,.](\d+)")


def ts_to_sec(ts):
    h, mi, s, ms = (int(g) for g in TS_RE.match(ts).groups())
    return h * 3600 + mi * 60 + s + ms / 1000.0


def parse_srt(srt_path):
    """Parse SRT; dedupe the rolling repeated lines of YouTube auto-captions."""
    text = srt_path.read_text(encoding="utf-8")
    blocks = re.split(r"\n\s*\n", text.strip())
    entries = []
    for b in blocks:
        lines = [l for l in b.splitlines() if l.strip()]
        if len(lines) < 2:
            continue
        time_line = next((l for l in lines if "-->" in l), None)
        if not time_line:
            continue
        start_s = time_line.split("-->")[0].strip()
        content = lines[lines.index(time_line) + 1:]
        entries.append({"start": ts_to_sec(start_s), "lines": content})
    seen_tail = None
    out = []
    for e in entries:
        new_lines = []
        for l in e["lines"]:
            l = re.sub(r"<[^>]+>", "", l).strip()
            if not l or l == seen_tail:
                continue
            new_lines.append(l)
            seen_tail = l
        if new_lines:
            out.append({"start": e["start"], "text": " ".join(new_lines)})
    print(f"parsed {len(out)} unique caption lines")
    return out


def group_captions(slides, captions):
    for s in slides:
        s["text"] = " ".join(
            c["text"] for c in captions if s["start"] <= c["start"] < s["end"]
        )


def write_summary(slides, path):
    lines = []
    for i, s in enumerate(slides):
        dur = s["end"] - s["start"]
        m, sec = divmod(int(s["start"]), 60)
        lines.append(
            f"{i+1:3d} {m:02d}:{sec:02d} dur={dur:5.0f}s "
            f"chars={len(s['text']):4d} {s['text'][:90]}"
        )
    path.write_text("\n".join(lines), encoding="utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("workdir")
    ap.add_argument("--video", default="video.mp4")
    ap.add_argument("--srt", default="video.en.srt")
    ap.add_argument("--interval", type=float, default=2.0)
    ap.add_argument("--threshold", type=int, default=10,
                    help="phash distance; higher = fewer/merged segments")
    args = ap.parse_args()

    workdir = Path(args.workdir)
    frames_dir = workdir / "frames"
    slides_dir = workdir / "slides"

    extract_frames(workdir / args.video, frames_dir, args.interval)
    slides = detect_slides(frames_dir, args.interval, args.threshold)
    pick_representative_frames(slides, frames_dir, slides_dir, args.interval)
    captions = parse_srt(workdir / args.srt)
    group_captions(slides, captions)

    (workdir / "slides.json").write_text(
        json.dumps(slides, ensure_ascii=False, indent=1), encoding="utf-8")
    write_summary(slides, workdir / "segments.txt")
    total = sum(len(s["text"]) for s in slides)
    print(f"wrote slides.json ({len(slides)} segments, {total} transcript chars)")
    print("wrote segments.txt (read it to plan chapters)")


if __name__ == "__main__":
    main()
