"""Look at a finished edit the way a viewer would: check every change on screen, not one frame in the middle.

usage: python look.py <job_dir> [video.mp4]
Cuts three moments out of every effect, card, b-roll and camera move (just after it starts, the middle, just before it
ends) plus the first and last pictures, writes the time, what it is and what is being said under each one, and lays them
out on sheets of 12: <job_dir>/look/sheet-01.png, 02, ... Also prints a health check: size, length, loudness, black or
frozen stretches, and any two things that overlap.
Look at every sheet before the video is delivered.
"""
import json, math, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

_SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FX = os.path.join(_SKILL, 'effects')
if not os.path.isdir(os.path.join(FX, 'scripts')): FX = os.path.join(os.path.expanduser('~'), '.claude', 'skills', 'effects')
INTER = os.path.join(FX, 'fonts', 'Inter.ttf')


def load(job, name, default):
    p = os.path.join(job, name)
    return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else default


def probe(path):
    j = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_type,codec_name,width,height,pix_fmt,r_frame_rate,duration:format=duration,size',
                                   '-of', 'json', path], capture_output=True, text=True, check=True).stdout)
    v = next(s for s in j['streams'] if s['codec_type'] == 'video'); a = next((s for s in j['streams'] if s['codec_type'] == 'audio'), None)
    n, d = v['r_frame_rate'].split('/')
    return v, a, float(n) / float(d or 1), float(v.get('duration') or j['format']['duration']), int(j['format']['size'])


def main():
    job = sys.argv[1]; video = sys.argv[2] if len(sys.argv) > 2 else os.path.join(job, 'final.mp4')
    v, a, fps, dur, size = probe(video)
    intro = 0.0
    if (load(job, 'cards.json', {}) or {}).get('intro') and os.path.exists(os.path.join(job, 'intro.mp4')) and os.path.basename(video).startswith(('final', 'joined')):
        intro = probe(os.path.join(job, 'intro.mp4'))[3]
    fx = load(job, 'fx.json', {'effects': []}); fx = fx.get('effects', fx) if isinstance(fx, dict) else fx
    edit = load(job, 'edit.json', {}); words = load(job, 'words.json', [])
    things = [(float(e['start']), float(e['end']), e['fx'], 'effect') for e in fx]
    things += [(float(c['start']), float(c['end']), c['type'] + ' card', 'card') for c in edit.get('cards', [])]
    things += [(float(b['start']), float(b['end']), 'b-roll ' + re.sub(r'^(https?://)?(www\.)?', '', str(b.get('label') or ''))[:12], 'b-roll') for b in edit.get('broll', [])]
    cams = [(float(c['t']), float(c['t']) + float(c.get('dur', 2.0)), 'camera ' + c.get('move', 'punch'), 'camera') for c in edit.get('camera', [])]
    things.sort()
    talk = min(dur, intro + float((load(job, 'probe.json', {}) or {}).get('duration') or dur))   # where the end card starts

    shots = [(0.0, 'first picture'), (max(0, dur - 2 / fps), 'last picture')]
    for s, e, name, _ in things + cams:
        e = min(e, dur - intro); in_ = min(0.12, (e - s) / 6)
        shots += [(s + in_ + intro, name + ' in'), ((s + e) / 2 + intro, name), (e - in_ + intro, name + ' out')]
    if dur - talk > 0.6: shots.append(((talk + dur) / 2, 'end card'))
    if intro > 0.6: shots.append((intro / 2, 'intro card'))
    covered = lambda t: any(s <= t - intro <= e for s, e, *_ in things)
    shots += [(t, 'captions') for t in np.arange(1.0 + intro, talk - 0.5, 3.0) if not covered(t)]
    shots = sorted({(round(min(max(t, 0), dur - 1 / fps), 2), n) for t, n in shots})

    W, H = int(v['width']), int(v['height']); cols = 6 if H >= W else 3; tw = 330 if H >= W else 620; th = int(tw * H / W); bar = 64
    font = ImageFont.truetype(INTER, 21); small = ImageFont.truetype(INTER, 18)

    def cut(item):
        t, name = item
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.3f}', '-i', video, '-frames:v', '1', '-vf', f'scale={tw}:{th}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
        im = Image.new('RGB', (tw, th + bar), (24, 24, 28))
        if len(raw) == tw * th * 3: im.paste(Image.frombytes('RGB', (tw, th), raw), (0, 0))
        said = re.sub(r' (?=[-\'])', '', ' '.join(w['w'] for w in words if w['s'] < t - intro + 0.6 and w['e'] > t - intro - 0.6))
        d = ImageDraw.Draw(im); d.text((8, th + 6), f'{t:.2f}s  {name}'[:34], font=font, fill=(255, 214, 10)); d.text((8, th + 34), said[-38:], font=small, fill=(225, 225, 230))
        return im

    out = os.path.join(job, 'look'); os.makedirs(out, exist_ok=True)
    for f in os.listdir(out):
        if re.fullmatch(r'sheet-\d+\.png', f): os.remove(os.path.join(out, f))
    with ThreadPoolExecutor(4) as ex: ims = list(ex.map(cut, shots))
    per = 12; sheets = []; count = max(1, len(ims) // per + (len(ims) % per > cols))   # a few left over go on the sheet before
    for k in range(count):
        part = ims[k * per:(k + 1) * per if k < count - 1 else None]; rows = math.ceil(len(part) / cols)
        sh = Image.new('RGB', (cols * (tw + 8) - 8, rows * (th + bar + 8) - 8), (60, 60, 66))
        for i, im in enumerate(part): sh.paste(im, ((i % cols) * (tw + 8), (i // cols) * (th + bar + 8)))
        p = os.path.join(out, f'sheet-{k + 1:02d}.png'); sh.save(p); sheets.append(p)

    notes = []
    log = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', video, '-vf', 'scale=270:-2,blackdetect=d=0.12:pix_th=0.06,freezedetect=n=0.0006:d=1.2', '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True, errors='replace').stderr
    lufs = re.findall(r'I:\s+(-?[\d.]+) LUFS', log); peak = re.findall(r'Peak:\s+(-?[\d.]+) dBFS', log)
    for s, e in re.findall(r'black_start:([\d.]+) black_end:([\d.]+)', log): notes.append(f'black from {float(s):.2f}s to {float(e):.2f}s')
    for s in re.findall(r'freeze_start: ([\d.]+)', log):
        if float(s) < talk - 0.1: notes.append(f'the picture stands still from {float(s):.2f}s')
    for i, x in enumerate(things):
        for y in things[i + 1:]:
            if min(x[1], y[1]) - max(x[0], y[0]) > 0.25: notes.append(f'{x[2]} and {y[2]} are on screen together from {max(x[0], y[0]):.2f}s')
    if lufs and a and not -16 <= float(lufs[-1]) <= -12.5: notes.append(f'loudness is {lufs[-1]} LUFS (aim for about -14)')
    if peak and float(peak[-1]) > -0.8: notes.append(f'the loudest peak is {peak[-1]} dB (keep it under -1)')
    if not a: notes.append('there is no sound')
    if v.get('pix_fmt') != 'yuv420p': notes.append(f'pixel format {v.get("pix_fmt")} may not play on phones')
    print(json.dumps({'video': os.path.abspath(video), 'size': [W, H], 'fps': round(fps, 2), 'seconds': round(dur, 2), 'mb': round(size / 1e6, 1),
                      'loudness': float(lufs[-1]) if lufs else None, 'moments': len(shots), 'to_check': notes, 'sheets': sheets}, indent=1))


if __name__ == '__main__':
    main()
