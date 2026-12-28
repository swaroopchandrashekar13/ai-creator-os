"""The 18 Shorts for Instagram, Facebook, Threads and LinkedIn: the same video, but the last card names the channel, because no link can be tapped there."""
import json, os, subprocess, sys
import cairocffi as cairo, numpy as np
from PIL import Image, ImageDraw, ImageFont
F = '/home/claude/swaroopchandrashekar13/cos-flagship/backend/creator_os/photo_doc/fonts/barlow-condensed.ttf'
W = json.load(open('where.json'))
def card(key: str, y: int) -> int:
    """A closed box over the old two lines and their arrow; what stood there would show through anything less."""
    top, h = y - 166, 356
    s = 3; im = Image.new('RGBA', (1080 * s, h * s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((110 * s, 0, 970 * s, h * s - 1), 30 * s, fill=(15, 16, 21, 255), outline=(246, 196, 36, 255), width=5 * s)
    big = lambda n: ImageFont.truetype(F, n * s)
    d.text((540 * s, 98 * s), 'Full film on YouTube:', font=big(82), fill=(250, 250, 248, 255), anchor='mm', stroke_width=s, stroke_fill=(250, 250, 248, 255))
    d.text((540 * s, 228 * s), 'FATAL FLAWS', font=big(150), fill=(246, 196, 36, 255), anchor='mm', stroke_width=2 * s, stroke_fill=(246, 196, 36, 255))
    im.resize((1080, h), Image.LANCZOS).save(f'{key}.png'); return top
only = sys.argv[1:]
for key, w in ((k, W[k]) for k in (only or W)):

    top = card(key, w['y']); g = max(0.0, w['t'] - 0.20)
    fx = f"[1:v]format=rgba,fade=t=in:st={g:.3f}:d=0.17:alpha=1[p];[0:v][p]overlay=0:{top}:enable='gte(t,{g:.3f})',format=yuv420p[v]"
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', w['src'], '-loop', '1', '-framerate', f"{w['fps']}", '-t', f"{w['n'] / w['fps']:.3f}", '-i', f'{key}.png', '-filter_complex', fx, '-map', '[v]', '-map', '0:a',
                    '-frames:v', str(w['n']), '-c:v', 'libx265', '-preset', 'veryfast', '-crf', '22', '-x265-params', 'log-level=error', '-tag:v', 'hvc1', '-c:a', 'aac', '-b:a', '160k', '-ar', '48000', '-movflags', '+faststart', f'{key}.tmp.mp4'], check=True)
    os.replace(f'{key}.tmp.mp4', f'{key}.mp4')
    subprocess.run(f'rm -f p/{key}.*; split -b 3780000 -d -a 2 --additional-suffix=.bin {key}.mp4 p/{key}. && echo "{key} $(ls p/{key}.* | wc -l) $(sha256sum {key}.mp4 | cut -d" " -f1)" >> queue.txt', shell=True, check=True)
    print(key, 'card from', round(g, 2), round(os.path.getsize(f'{key}.mp4') / 1e6, 1), 'MB', flush=True)
