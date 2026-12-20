"""Check a finished episode with ffprobe and a full FFmpeg video/audio decode."""
import argparse
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import re
import subprocess


def validate(args):
    path = args.input.resolve(strict=True)
    info = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)
    ]))
    video = [s for s in info["streams"] if s["codec_type"] == "video"]
    audio = [s for s in info["streams"] if s["codec_type"] == "audio"]
    subs = [s for s in info["streams"] if s["codec_type"] == "subtitle"]
    if not video or not audio:
        raise ValueError("A video track and a stereo mix are required")
    v, a = video[0], audio[0]
    meter = f"loudnorm=I={args.lufs}:TP={args.true_peak}:LRA=11:print_format=json"
    decode = subprocess.run([
        "ffmpeg", "-nostdin", "-hide_banner", "-nostats", "-xerror", "-v", "info",
        "-threads", "4", "-i", str(path), "-map", "0:v:0", "-map", "0:a:0",
        "-af", meter, "-f", "null", "-"
    ], stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    text = decode.stderr.decode("utf-8", errors="replace")
    matches = re.findall(r'\{\s*"input_i"\s*:[^{}]+\}', text)
    if not matches:
        raise ValueError(f"Cannot read the loudness report for {path.name}.\n{text[-1200:]}")
    loudness = json.loads(matches[-1])
    checks = {
        "full_decode": decode.returncode == 0,
        "streams": len(video) == 1 and len(audio) == args.audio_streams and len(subs) == args.subtitle_streams,
        "resolution": (v["width"], v["height"]) == (args.width, args.height),
        "codec": v["codec_name"] == args.codec,
        "format": v["pix_fmt"] == args.pixel_format,
        "fps": Fraction(v["avg_frame_rate"]) == Fraction(str(args.fps)),
        "frames": int(v.get("nb_frames", -1)) == round(args.duration * args.fps),
        "duration": abs(float(info["format"]["duration"]) - args.duration) <= args.duration_tolerance,
        "stereo": int(a["sample_rate"]) == args.audio_rate and int(a["channels"]) == 2,
        "loudness": abs(float(loudness["input_i"]) - args.lufs) < 0.5,
        "true_peak": float(loudness["input_tp"]) <= args.true_peak,
    }
    with path.open("rb") as f:
        digest = hashlib.file_digest(f, "sha256").hexdigest()
    return {"file": path.name, "sha256": digest, "checks": checks, "passed": all(checks.values()),
            "loudness": loudness}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["validate"])
    parser.add_argument("input", type=Path)
    parser.add_argument("--report", type=Path, required=True)
    for key in ["width", "height", "audio-rate", "subtitle-streams", "audio-streams"]:
        parser.add_argument("--" + key, type=int, required=True)
    for key in ["duration", "duration-tolerance", "fps", "lufs", "true-peak"]:
        parser.add_argument("--" + key, type=float, required=True)
    for key in ["codec", "pixel-format"]:
        parser.add_argument("--" + key, required=True)
    args = parser.parse_args()
    report = validate(args)
    if args.report.resolve() == args.input.resolve():
        raise ValueError("Use a separate report path")
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(args.input.name, "PASS" if report["passed"] else "FAIL")
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
