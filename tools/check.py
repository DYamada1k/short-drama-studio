"""Offline preflight for short-drama-studio. Does not use any account."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

root = Path(__file__).resolve().parents[1]
skill = root / ".agents/skills/short-drama-studio"
studio = skill / "scripts/studio.py"
parser = argparse.ArgumentParser()
parser.add_argument("--font", default="Meiryo" if sys.platform == "win32" else "Hiragino Sans" if sys.platform == "darwin" else "Noto Sans CJK JP")
parser.add_argument("--demo", action="store_true", help="Create a silent 4-second subtitle sample")
parser.add_argument("--test-promos", action="store_true", help="Check all three endings with a synthetic 30-second source")
args = parser.parse_args()


def run(*cmd):
    return subprocess.check_output(list(map(str, cmd))).decode("utf-8", errors="replace")


def sample(folder, seconds):
    source = folder / "sample.mp4"
    run("ffmpeg", "-nostdin", "-v", "error", "-f", "lavfi", "-i",
        f"color=c=0x12474b:s=360x640:r=24:d={seconds}", "-f", "lavfi", "-i",
        "anullsrc=r=48000:cl=stereo", "-t", seconds, "-c:v", "libx264", "-c:a", "aac", source)
    csv = folder / "lines.csv"
    csv.write_text("start,end,text\n0.1,1.5,字幕のテストです\n"
                   f"{seconds-2},{seconds-0.1},最後まで読めますか？\n", encoding="utf-8")
    return [sys.executable, studio, "finish", source, "--csv", csv, "--font", args.font]


def verify(path, seconds):
    tracks = json.loads(run("ffprobe", "-v", "error", "-show_streams", "-of", "json", path))["streams"]
    video = next((s for s in tracks if s["codec_type"] == "video"), {})
    audio = next((s for s in tracks if s["codec_type"] == "audio"), {})
    if (video.get("width") != 1080 or video.get("height") != 1920
            or video.get("r_frame_rate") != "24/1" or int(video.get("nb_frames", 0)) != seconds * 24
            or video.get("codec_name") != "h264" or audio.get("codec_name") != "aac"
            or any(abs(float(t.get("duration", 0)) - seconds) > 1/24 for t in (video, audio))):
        sys.exit(f"Unexpected media format or duration: {path}")


def thumbnail(path, second):
    data = subprocess.check_output([
        "ffmpeg", "-nostdin", "-v", "error", "-ss", str(second), "-i", str(path),
        "-frames:v", "1", "-vf", "scale=54:96", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"
    ])
    if len(data) != 54 * 96 * 3:
        sys.exit(f"Missing frame at {second}s: {path}")
    return data


def test_promos(folder):
    base = sample(folder, 30)
    # Compare the finished video with the named source after FPS conversion and re-encoding.
    refs = {name: thumbnail(skill / "assets" / f"{name}.mp4", 1)
            for name in ("nishishinjuku", "inshijuku")}
    for name in ("none", *refs):
        out = folder / f"{name}.mp4"
        run(*base, "--promo", name, "--out", out)
        seconds = 30 if name == "none" else 33
        verify(out, seconds)
        if name in refs:
            frame = thumbnail(out, 31)
            errors = {k: sum(abs(a-b) for a, b in zip(frame, ref)) / len(frame)
                      for k, ref in refs.items()}
            if min(errors, key=errors.get) != name or errors[name] > 10:
                sys.exit(f"Incorrect ending for {name}: {errors}")
        print(f"OK: {name} ({seconds}s, {seconds * 24} frames, H.264/AAC)")


if sys.version_info < (3, 10):
    sys.exit("Python 3.10+ is required")
if not studio.is_file():
    sys.exit("Missing .agents folder. Extract the entire ZIP first.")
for tool in ("ffmpeg", "ffprobe"):
    if not shutil.which(tool):
        sys.exit("Missing " + tool + " on PATH")
    print(run(tool, "-version").splitlines()[0])
for flag, name in [("-filters", "ass"), ("-encoders", "libx264"), ("-encoders", "aac")]:
    if name not in run("ffmpeg", "-hide_banner", flag).split():
        sys.exit("Missing FFmpeg feature: " + name)
print("Offline editing checks passed. Dreamina CLI (required for generation) on PATH:",
      bool(shutil.which("dreamina-canvas")))
if args.demo:
    work = root / "work"
    work.mkdir(exist_ok=True)
    path = Path(tempfile.mkdtemp(prefix="test-", dir=work))
    output = path / "demo.mp4"
    run(*sample(path, 4), "--out", output)
    verify(output, 4)
    print("Open the silent 4-second test and verify Japanese text:", output)
if args.test_promos:
    with tempfile.TemporaryDirectory() as folder:
        test_promos(Path(folder))
