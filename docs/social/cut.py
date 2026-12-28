"""A long film cut into upright parts: title on top, the film in the middle, the words underneath, and at the end what the next part answers. Usage: cut.py KEY..."""
import json, os, re, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D = '/home/claude/swaroopchandrashekar13/cos-flagship/backend'
F = D + '/creator_os/photo_doc/fonts/barlow-condensed.ttf'
YEL, WHT, DARK = (246, 196, 36, 255), (250, 250, 248, 255), (15, 16, 21, 255)
MARS, IND = D + '/data/photo-doc/mars/mars', D + '/data/photo-doc/chandrayaan/chandrayaan'
# key: film, from, to, small line, big title, badge, the last card (two lines)
PARTS = {
 'mars1': (MARS, 0.0, 64.95, 'NASA LOST THIS SPACECRAFT', 'BECAUSE OF ONE|MISTAKE', 'PART 1 OF 5', 'Next: PART 2', 'What pushed it down?'),
 'mars2': (MARS, 65.30, 133.25, "NASA'S LOST SPACECRAFT", 'WHAT PUSHED|IT DOWN?', 'PART 2 OF 5', 'Next: PART 3', 'Somebody noticed.'),
 'mars3': (MARS, 133.60, 214.60, "NASA'S LOST SPACECRAFT", "YOU'RE IN CHARGE:|A OR B?", 'PART 3 OF 5', 'Next: PART 4', 'What NASA did'),
 'mars4': (MARS, 214.85, 270.20, "NASA'S LOST SPACECRAFT", 'IT WAS NOT|THE MISTAKE', 'PART 4 OF 5', 'Next: PART 5', "India's first try"),
 'mars5': (MARS, 270.45, 323.35, "INDIA'S FIRST SPACECRAFT AT MARS", 'IT WORKED ON|THE FIRST TRY', 'PART 5 OF 5', 'Full film on YouTube:', 'FATAL FLAWS'),
 'moon4': (IND, 260.05, 318.90, "THE LANDER'S OWN CAMERA", 'INDIA LANDS|ON THE MOON', 'CHANDRAYAAN-3', 'Full film on YouTube:', 'FATAL FLAWS'),
}
TOP, HIGH = 640, 608  # where the film stands
HOLD = 2.3            # seconds of the last card
font = lambda n: ImageFont.truetype(F, n)
def bold(d, xy, s, n, col, anchor='mm', w=2): d.text(xy, s, font=font(n), fill=col, anchor=anchor, stroke_width=w, stroke_fill=col)
def fit(s, n, wide):
    while font(n).getlength(s) > wide: n -= 2
    return n
def frame(key, small, big, badge):
    im = Image.new('RGBA', (1080, 1920), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    b = int(font(44).getlength(badge)) + 56
    d.rounded_rectangle((540 - b / 2, 196, 540 + b / 2, 262), 33, fill=YEL); bold(d, (540, 229), badge, 44, DARK, w=1)
    bold(d, (540, 312), small, fit(small, 52, 940), WHT, w=1)
    rows = big.split('|'); n = min(fit(r, 132, 960) for r in rows)
    for k, r in enumerate(rows): bold(d, (540, 418 + k * n * 1.0), r, n, YEL)
    d.rectangle((0, TOP - 5, 1080, TOP - 1), fill=YEL); d.rectangle((0, TOP + HIGH, 1080, TOP + HIGH + 4), fill=YEL)
    im.save(f'{key}-top.png')
def last(key, a, b):
    im = Image.new('RGBA', (1080, 1920), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((90, 1282, 990, 1560), 30, fill=DARK, outline=YEL, width=5)
    bold(d, (540, 1358), a, 78, WHT, w=1); bold(d, (540, 1470), b, fit(b, 124, 800), YEL, w=1)
    im.save(f'{key}-end.png')
def stamp(t): t = max(0, t); return f'{int(t // 3600)}:{int(t // 60) % 60:02d}:{t % 60:05.2f}'
def words(key, srt, a, b):
    """The subtitles in short rows, two at a time, each piece as long as its share of the letters."""
    out = ['[Script Info]', 'PlayResX: 1080', 'PlayResY: 1920', 'WrapStyle: 2', '', '[V4+ Styles]',
           'Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding',
           'Style: w,Barlow Condensed ExtraBold,84,&H00F8FAFA,&H00F8FAFA,&H00100F0E,&H80000000,0,0,0,0,100,100,0,0,1,6,0,8,60,60,1296,1', '', '[Events]', 'Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text']
    sec = lambda s: sum(float(x) * m for x, m in zip(s.replace(',', '.').split(':'), (3600, 60, 1)))
    for block in open(srt + '.srt', encoding='utf-8').read().strip().split('\n\n'):
        l = block.split('\n'); s, e = (sec(x) for x in l[1].split(' --> ')); text = ' '.join(l[2:])
        if e <= a + 0.05 or s >= b - 0.05: continue
        rows, row = [], ''
        for w in text.split():
            if row and font(84).getlength(row + ' ' + w) > 900: rows.append(row); row = w
            else: row = (row + ' ' + w).strip()
        rows.append(row); pairs = [rows[i:i + 2] for i in range(0, len(rows), 2)]; total = sum(len(' '.join(p)) for p in pairs); t = s
        for p in pairs:
            u = t + (e - s) * len(' '.join(p)) / total
            out.append(f'Dialogue: 0,{stamp(t - a)},{stamp(u - a)},w,,0,0,0,,' + r'\N'.join(p)); t = u
    open(f'{key}.ass', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
for key in sys.argv[1:] or PARTS:
    film, a, b, small, big, badge, e1, e2 = PARTS[key]; frame(key, small, big, badge); last(key, e1, e2); words(key, film, a, b); n = b - a
    fx = (f"[0:v]split[x][y];[x]scale=270:152,boxblur=6:2,scale=3414:1920,crop=1080:1920,eq=brightness=-0.10:saturation=0.7,colorchannelmixer=rr=0.42:gg=0.42:bb=0.42[bg];[y]scale=1080:608:flags=lanczos[v];"
          f"[bg][v]overlay=0:{TOP}[m];[m][1:v]overlay=0:0[t];[t]subtitles={key}.ass:fontsdir={os.path.dirname(F)}[s];[s]tpad=stop_mode=clone:stop_duration={HOLD}[h];"
          f"[2:v]format=rgba,fade=t=in:st={n - 0.1:.2f}:d=0.25:alpha=1[q];[h][q]overlay=0:0:enable='gte(t,{n - 0.1:.2f})',format=yuv420p[out];[0:a]afade=t=out:st={n - 0.12:.2f}:d=0.12,apad=pad_dur={HOLD}[au]")
    total = n + HOLD
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{a:.3f}', '-t', f'{n:.3f}', '-i', film + '.mp4', '-loop', '1', '-framerate', '30', '-t', f'{total:.3f}', '-i', f'{key}-top.png', '-loop', '1', '-framerate', '30', '-t', f'{total:.3f}', '-i', f'{key}-end.png',
                    '-filter_complex', fx, '-map', '[out]', '-map', '[au]', '-t', f'{total:.3f}', '-r', '30', '-c:v', 'libx265', '-preset', 'veryfast', '-crf', '23', '-x265-params', 'log-level=error', '-tag:v', 'hvc1', '-c:a', 'aac', '-b:a', '160k', '-ar', '48000', '-movflags', '+faststart', f'{key}.tmp.mp4'], check=True)
    os.replace(f'{key}.tmp.mp4', f'{key}.mp4')
    subprocess.run(f'rm -f p/{key}.*; split -b 3780000 -d -a 2 --additional-suffix=.bin {key}.mp4 p/{key}. && echo "{key} $(ls p/{key}.* | wc -l) $(sha256sum {key}.mp4 | cut -d" " -f1)" >> queue.txt', shell=True, check=True)
    print(key, round(total, 1), 's', round(os.path.getsize(f'{key}.mp4') / 1e6, 1), 'MB', flush=True)
