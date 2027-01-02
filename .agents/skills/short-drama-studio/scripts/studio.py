"""Local helper for short-drama-studio. No network or API calls."""
import argparse,csv,json,subprocess as sp,tempfile,math
from pathlib import Path

ASSETS = Path(__file__).resolve().parents[1] / 'assets'
PROMOS = {
    'none': None,
    'nishishinjuku': ASSETS / 'nishishinjuku.mp4',
    'inshijuku': ASSETS / 'inshijuku.mp4',
}

def ff(*args,cwd=None):
    sp.run(['ffmpeg','-nostdin','-v','error','-n',*map(str,args)],cwd=cwd,check=True)

def streams(path):
    if not path.is_file():
        raise ValueError(f'Missing media: {path}')
    return json.loads(sp.check_output([
        'ffprobe', '-v', 'error', '-show_streams', '-of', 'json', str(path.resolve())
    ]))['streams']

def duration(path):
    return float(next(x['duration'] for x in streams(path) if x['codec_type']=='video'))

def check_media(path, seconds):
    tracks = streams(path)
    video = next((s for s in tracks if s['codec_type'] == 'video'), None)
    audio = next((s for s in tracks if s['codec_type'] == 'audio'), None)
    if not video or not audio:
        raise ValueError(f'Expected video and audio tracks: {path}')
    if not math.isclose(float(video.get('duration', 0)), seconds, abs_tol=1/24 + 1e-6):
        raise ValueError(f'Expected {seconds} seconds of video: {path}')
    if seconds == 3 and not math.isclose(float(audio.get('duration', 0)), 3, abs_tol=1/24):
        raise ValueError(f'Expected 3 seconds of promo audio: {path}')

def finish_inputs(a):
    if a.promo is None:
        # Preserve the existing general-purpose local editor and --end option.
        files = a.clips + ([a.end] if a.end else [])
        return files, [round(duration(x)*24)/24 for x in files]

    if len(a.clips) != 1:
        raise ValueError('--promo requires one 30-second source without an ending')
    check_media(a.clips[0], 30)
    promo = PROMOS[a.promo]
    if promo is None:
        return a.clips, [30]
    check_media(promo, 3)
    return [a.clips[0], promo], [30, 3]

def bridge(a):
    total=duration(a.clip)
    for l,r in a.voice:
        if not 0<=l<r<=total:raise ValueError('Check voice time range')
    a.folder.mkdir(parents=True,exist_ok=False)
    # Decode the tail in order; preserve the last decoded image.
    ff('-ss',max(0,total-2),'-i',a.clip.resolve(),'-an','-fps_mode','passthrough','-update','1',a.folder/'last.png')
    if not (a.folder/'last.png').is_file():raise ValueError('No frames decoded')
    for n,(l,r) in enumerate(a.voice,1):
        ff('-ss',l,'-i',a.clip.resolve(),'-t',r-l,'-vn','-ac','1','-ar','44100','-c:a','pcm_s16le',a.folder/f'voice{n}.wav')
def stamp(t):
    z=round(100*t)
    return f'{z//360000}:{z//6000%60:02d}:{z//100%60:02d}.{z%100:02d}'
def subs(a,total,path):
    if any(ch in a.font for ch in ',\r\n'):raise ValueError('font name')
    hdr=f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Main,{a.font},64,&H00FFFFFF,&H00FFFFFF,&H48000000,&H48000000,-1,0,0,0,100,100,0,0,3,9,0,5,0,0,0,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    with a.csv.open(encoding='utf-8-sig',newline='') as f:
        rows=sorted((float(r['start']),float(r['end']),r['text'].strip()) for r in csv.DictReader(f))
    if not rows:raise ValueError('No captions')
    ends=[0,0]
    for l,r,s in rows:
        if not 0<=l<r<=total+.05 or not 0<len(s)<=16 or any(k in s for k in '{}\\\n\r'):raise ValueError(f'Check cue {l} {r} {s} (max 16 characters)')
        until=min(r+a.hold,total)
        if min(ends)>l:raise ValueError(f'Three caption lines at {l}')
        lane=0 if ends[0]<=l else 1
        ends[lane]=until
        hdr+=f'Dialogue: 0,{stamp(l)},{stamp(until)},Main,,0,0,0,,{{\\an5\\pos(520,{1220+lane*100})}}{s}\n'
    path.write_text(hdr,encoding='utf-8-sig')
def finish(a):
    files, lens = finish_inputs(a)
    if not math.isfinite(a.hold) or a.hold<0:raise ValueError('hold')
    args=[];g=[];ins=''
    for k,(x,d) in enumerate(zip(files,lens)):
        args+=['-i',x.resolve()]
        g+=[f'[{k}:v]setpts=PTS-STARTPTS,fps=24,scale=1080:1920:force_original_aspect_ratio=decrease:force_divisible_by=2,pad=1080:1920:(ow-iw)/2:(oh-ih)/2,setsar=1,format=yuv420p,tpad=stop_mode=clone:stop_duration=1,trim=end_frame={round(d*24)}[v{k}]',
            f'[{k}:a]aresample=48000,aformat=channel_layouts=stereo,apad,atrim=end_sample={round(d*48000)},asetpts=N/SR/TB[a{k}]']
        ins+=f'[v{k}][a{k}]'
    g+=[ins+f'concat=n={len(files)}:v=1:a=1[v][a]','[v]ass=titles.ass[out]']
    with tempfile.TemporaryDirectory() as td:
        subs(a,sum(lens[:len(a.clips)]),Path(td)/'titles.ass')
        ff(*args,'-filter_complex',';'.join(g),'-map','[out]','-map','[a]','-c:v','libx264','-preset','fast','-crf','16','-c:a','aac','-b:a','192k','-movflags','+faststart',a.out.resolve(),cwd=td)
    print(a.out, duration(a.out),'seconds')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    cmd=p.add_subparsers(required=True)
    b=cmd.add_parser('bridge');b.add_argument('clip',type=Path);b.add_argument('folder',type=Path)
    b.add_argument('--voice',action='append',nargs=2,type=float,default=[]);b.set_defaults(fn=bridge)
    f=cmd.add_parser('finish');f.add_argument('clips',nargs='+',type=Path)
    ending = f.add_mutually_exclusive_group()
    ending.add_argument('--promo', choices=PROMOS,
                        help='Use one 30-second source and select a bundled 3-second ending or none')
    ending.add_argument('--end', type=Path, help='Custom ending for legacy edits')
    f.add_argument('--csv',type=Path,required=True);f.add_argument('--out',type=Path,required=True)
    f.add_argument('--hold',type=float,default=1);f.add_argument('--font',default='Meiryo');f.set_defaults(fn=finish)
    opts = p.parse_args()
    try:
        opts.fn(opts)
    except ValueError as exc:
        p.error(str(exc))
