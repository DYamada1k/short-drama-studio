"""Offline preflight for short-drama-studio. Does not use any account."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

root = Path(__file__).resolve().parents[1]
studio = root / ".agents/skills/short-drama-studio/scripts/studio.py"
parser = argparse.ArgumentParser()
parser.add_argument("--font", default="Meiryo" if sys.platform == "win32" else "Hiragino Sans" if sys.platform == "darwin" else "Noto Sans CJK JP")
parser.add_argument("--demo", action="store_true")
args = parser.parse_args()

def run(*cmd):
    return subprocess.check_output(list(map(str,cmd))).decode("utf-8", errors="replace")

if sys.version_info < (3,10):
    sys.exit("Python 3.10+ is required")
if not studio.is_file():
    sys.exit("Missing .agents folder. Extract the entire ZIP first.")
for tool in ("ffmpeg","ffprobe"):
    if not shutil.which(tool):
        sys.exit("Missing " + tool + " on PATH")
    print(run(tool,"-version").splitlines()[0])
for flag,name in [("-filters","ass"),("-encoders","libx264"),("-encoders","aac")]:
    if name not in run("ffmpeg","-hide_banner",flag).split():
        sys.exit("Missing FFmpeg feature: "+name)
print("Offline checks passed. Dreamina CLI (optional):",bool(shutil.which("dreamina-canvas")))
if args.demo:
    work=root/"work"
    work.mkdir(exist_ok=True)
    path=Path(tempfile.mkdtemp(prefix="test-",dir=work))
    files=[]
    for i,color in enumerate(("0x12474b","0x823f25")):
        file=path/f"part{i}.mp4"
        run("ffmpeg","-nostdin","-v","error","-f","lavfi","-i",f"color=c={color}:s=360x640:r=24:d=2","-f","lavfi","-i","anullsrc=r=48000:cl=stereo","-t","2","-c:v","libx264","-c:a","aac",file)
        files.append(file)
    run(sys.executable,studio,"bridge",files[0],path/"refs","--voice","0.1","1.9")
    for f in ("last.png","voice1.wav"):
        if not (path/"refs"/f).stat().st_size:
            sys.exit("Empty reference "+f)
    csv=path/"lines.csv"
    csv.write_text("start,end,text\n0.1,1.5,前半の字幕です\n2,2.95,後半も読めますか？\n",encoding="utf-8")
    out=path/"demo.mp4"
    run(sys.executable,studio,"finish",*files,"--csv",csv,"--font",args.font,"--out",out)
    streams=json.loads(run("ffprobe","-v","error","-show_streams","-of","json",out))["streams"]
    v=next(x for x in streams if x["codec_type"]=="video")
    if (v["width"],v["height"],int(v["nb_frames"]))!=(1080,1920,96) or not any(s["codec_type"]=="audio" for s in streams):
        sys.exit("Unexpected output. Check ffmpeg.")
    print("Open the silent 4-second test and verify Japanese text:",out)
